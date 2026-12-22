//! The daemon of a machine, which holds each life by the path of its record (#983, section 8).
//!
//! A life lives while a holder holds it, each window that attached it and each pin, and for the
//! grace after its last holder left: then it writes its image and ends. Work that runs holds
//! nothing. The daemon listens before it opens a life, and each life opens on a thread of its own,
//! so the daemon answers each verb while a life opens, and a fault of one life ends that life
//! alone. Presence, who is attached now, is a verb and a frame of the daemon, never a fact of a
//! record.
//!
//! One task owns the lives and their holders, and each peer asks it through a [`Daemon`]. A daemon
//! of a new build takes the place of the one that runs only through [`upgrade`], never by a
//! takeover: the daemon that runs writes the image of each life, stops to listen, and gives
//! its lives and their pins, which the new one opens again. Each window then dials again and
//! attaches, with no loss. The handover first waits until no life runs a command, while the daemon
//! serves each peer, since the end of a life cuts its commands and no later life takes one again.
//! Each life writes its image then, while it goes on, so its end takes no time for one. A build of
//! another Monty reads no such image and can end a word of the record otherwise, so each life
//! crosses to that Monty in its place, on the one that ran it, and the new daemon replays no word.
//! A daemon from before that crossing keeps its place while it holds a life whose image the new
//! build does not read.
//! A program that asks the handover meanwhile takes the place of the one that asked before it,
//! which hears that the daemon stops and ends, so the newest build alone takes the place.
//! It then waits for each life to end, however long it takes: a life given up before its end would
//! still hold the lease of its record and the facts that its record does not hold yet, and the new
//! daemon would open a second life on that record.
//!
//! When the operator turns it on, the daemon also listens on the address of the machine on the
//! tailnet, by TCP and by WebSocket, and lets in each peer whose operator the access list names,
//! with the role that it gives (#983, D6). It can also listen on any network by TLS, where a
//! certificate that an authority of the daemon signed names each operator. A web view reaches no
//! socket of the machine, so the
//! daemon also opens a door of the windows, a WebSocket on loopback, which lets in the user alone:
//! the peer that gives the token that the daemon wrote in a file of its folder.
//!
//! An ask of the system to stop, as SIGTERM, ends each life with its image before the daemon ends,
//! as [`crate::stops`] says.

use std::{
  cmp::Reverse,
  collections::{BTreeSet, HashMap, HashSet},
  env,
  fmt::Display,
  fs, mem,
  net::{IpAddr, SocketAddr},
  path::{Path, PathBuf},
  pin::pin,
  sync::{Arc, LazyLock},
  time::{Duration, UNIX_EPOCH},
};

use furb::{
  engine::OPERATOR,
  image,
  life::{Answer as Answered, Log, Opening},
  skill::Places,
  value::Fault,
  view::{self, Name, Reach, Sent, WATCH},
  wire::parsed,
  world::{
    self, Catalog, Failed, Members, Roster, catalog, claude,
    config::{Change, Layers},
    login::{self, Provider, SignIn},
  },
};
use furb_wire::{Layer, protocol::Login};
use futures::{FutureExt, SinkExt, Stream, StreamExt, future};
use ignore::WalkBuilder;
use serde_json::Value;
use tokio::{
  net::{TcpListener, TcpStream},
  sync::{broadcast::error::RecvError, mpsc, oneshot, watch},
  task::{self, JoinSet, spawn_blocking},
  time::{self, Instant, sleep_until},
};
use tokio_util::codec::{Framed, LinesCodec};

use crate::{
  access::{Access, Ports, Roles},
  answers::Answerer,
  cards::{self, Session, Told},
  changes,
  ears::newest,
  error::{DaemonError, LifeError, ProtocolError, TransportError},
  event::{Event, Seq},
  git,
  holders::{Holders, Window},
  kits,
  life::{Command, Life, LifeHandle, Reply},
  opens::{self, Heard},
  protocol::{
    Account, Answer, BOUND, Card, Config, Draft, Files, Frame, Handed, Hello, Kind, Listed, Model,
    Mount, Open, PROTOCOL, Peer, Project, Request, Used, Verb,
  },
  reads::Read,
  records,
  serve::{Host, Outbox, PROGRAM, built, fixed, home_folder, serve, speaks},
  stall::{Quiet, Stall},
  stops::Stops,
  transport::{
    Accepted, Certified, Dialer, Door, Identity, Listener, Local, Tailscale, Tcp, Ticket, Who, own,
    upgraded,
  },
  trash,
  views::{Skill, Views},
};

/// How long a life with no holder lives, unless the settings of the daemon say otherwise.
pub const GRACE: Duration = Duration::from_secs(30);

/// How long the start of the daemon of a machine takes: a program that starts it waits that long
/// for it to listen, and the daemon then waits that long for its first peer.
pub const STARTING: Duration = Duration::from_secs(60);

/// How many frames of the events of a life may wait for a window before the daemon reads the next
/// event: a window that reads slowly stands behind the life, and reads the log of the life again
/// once it reads on, in the place of a copy of each event in its outbox. That read holds a place
/// and a reference for each event of the rest of the log, and keeps each such event until the
/// window has it.
const WAITING: usize = 256;

/// What the daemon opens each life on.
#[derive(Clone)]
pub struct Settings {
  /// The opening of each life, whose record and folder the daemon sets. Its log takes the reports
  /// of the daemon, as a peer that the transport refused, and stderr takes them when it has none.
  pub opening: Opening,
  /// How long a life with no holder lives before it writes its image and ends.
  pub grace: Duration,
  /// How long the daemon waits for its first peer before it ends, so a program that starts it and
  /// ends before it dials leaves no daemon.
  pub first: Duration,
  /// How long a life that holds an open act says no fact before the daemon tells each of its
  /// windows and its root chain that it stalled.
  pub stall: Duration,
  /// The daemon on the tailnet, when the operator turns it on in `host.json`.
  pub tailnet: Option<Tailnet>,
  /// The door of the daemon on any network by TLS, when the operator turns it on in
  /// `host.json`. Its roles are those of the tailnet when both stand.
  pub cloud: Option<Certified>,
  /// The file where the daemon writes the address and the token of its door of the windows, the
  /// WebSocket on loopback that a web view dials, when it opens one.
  pub door: Option<PathBuf>,
  /// The data folder of furb, whose `sessions` holds each session with no project: that of the
  /// user of the machine when none is given.
  pub data: Option<PathBuf>,
}

impl Settings {
  /// The access list of the network, which gives each operator of the tailnet and of TLS its role.
  fn roles(&self) -> Option<&Roles> {
    let tailnet = self.tailnet.as_ref().map(|one| one.identity.roles());
    tailnet.or_else(|| self.cloud.as_ref().map(Certified::roles))
  }
}

/// The daemon on the tailnet: who each peer is, and the ports where it listens on the address of
/// the machine.
#[derive(Debug, Clone)]
pub struct Tailnet {
  pub identity: Tailscale,
  pub ports: Ports,
}

/// The daemon of the machine served on the transport where it listens, until a daemon of a new
/// build takes its place. Its identity says who each peer is and the role that it holds.
pub async fn run<I>(identity: &I, listener: Listener, settings: Settings) -> Result<(), DaemonError>
where
  I: Identity<Stream = Accepted> + Clone + Send + 'static,
{
  served(identity, listener, settings, Vec::new()).await
}

/// This daemon in the place of the daemon that runs on the transport: that one writes the
/// image of each life, stops to listen and gives its lives and their pins, which this one
/// opens again. When no daemon answers, this one starts as [`run`] does. A daemon of another
/// protocol refuses the hello and names its own, so this one dials it again and says its hello in
/// that protocol: the hello and the handover keep their form across the versions, once the
/// window beside its program speaks the protocol of this one, as [`windowed`] says. A daemon that a
/// later program asks the handover of while it waits says that it stops, and this one ends, so
/// the program that asks last takes its place, and one daemon starts. `from` names the record of
/// the life that asked this build, whose commands the handover does not wait for.
pub async fn upgrade(
  local: &Local,
  settings: Settings,
  from: Option<String>,
) -> Result<(), DaemonError> {
  let log = settings.opening.log.clone();
  let (handed, asker) = match local.dial().await {
    Ok(stream) => {
      let answered = match handover(stream, PROTOCOL, from.clone()).await {
        Err(DaemonError::Refused(ProtocolError::Protocol { ours, .. })) if ours != PROTOCOL => {
          if !windowed(log.as_ref()).await {
            report(log.as_ref(), &"a later program takes the place of the daemon");
            return Ok(());
          }
          if let Some(life) = foreign(local.dial().await?, ours).await {
            return Err(DaemonError::Monty { life });
          }
          handover(local.dial().await?, ours, from).await
        }
        other => other,
      };
      let (handed, asker) = match answered {
        Ok(both) => both,
        Err(DaemonError::Refused(ProtocolError::Stopped)) => {
          report(log.as_ref(), &"a later program takes the place of the daemon");
          return Ok(());
        }
        Err(no) => return Err(no),
      };
      (handed, Some(asker))
    }
    Err(TransportError::Dial { .. }) => (Vec::new(), None),
    Err(no) => return Err(no.into()),
  };
  let listener =
    if asker.is_some() { local.listen_after_handover().await? } else { local.listen().await? };
  // The daemon that ran closes its windows once this peer is gone, so each window dials again
  // when this daemon listens.
  drop(asker);
  served(local, listener, settings, handed).await
}

/// Whether the window beside the program of this daemon speaks its protocol, as a build of furb
/// writes both programs, or stands nowhere. A build can write this program before the window, and
/// a window of the protocol before stays with the daemon that runs, which serves it, while this
/// daemon would refuse it, so the handover across protocols waits until a build writes that window
/// too. False once a later build replaced this program, which asks the handover again.
async fn windowed(log: Option<&Log>) -> bool {
  let Ok(program) = env::current_exe() else { return true };
  let born = built(&program);
  let window = program.with_file_name(format!("furb-window{}", env::consts::EXE_SUFFIX));
  let mut told = false;
  loop {
    let asked = window.clone();
    if !window.is_file()
      || matches!(spawn_blocking(move || speaks(&asked)).await, Ok(Some(PROTOCOL)))
    {
      return true;
    }
    if built(&program) != born {
      return false;
    }
    if !mem::replace(&mut told, true) {
      let window = window.display();
      report(log, &format_args!("the handover waits until {window} speaks protocol {PROTOCOL}"));
    }
    time::sleep(FOLLOW).await;
  }
}

/// The first version of the protocol whose daemon crosses its lives, at a handover, to the Monty of
/// the build that asks it.
const CROSSES: u32 = 91;

/// A life that the daemon of a stream holds and that this build cannot take with no drift: its
/// image holds the session of another Monty, so this build would replay its record, and a word that
/// ends otherwise on this Monty drifts. A daemon from [`CROSSES`] on crosses each of its lives, so
/// it holds none. A daemon whose list this build does not read names none, and gives its place.
async fn foreign(stream: <Local as Dialer>::Stream, protocol: u32) -> Option<String> {
  if protocol >= CROSSES {
    return None;
  }
  let mut lines = Framed::new(stream, LinesCodec::new_with_max_length(BOUND));
  let hello = Verb::Hello(Hello { protocol, kind: Kind::Daemon, name: None, role: None });
  for (id, verb) in [(0, hello), (1, Verb::List { config: None })] {
    lines.send(serde_json::to_string(&Request { id, verb }).ok()?).await.ok()?;
  }
  loop {
    let heard = lines.next().await?.ok()?;
    match serde_json::from_str::<Frame>(&heard).ok()? {
      Frame::Reply { answer: Answer::Lives(listed), .. } => {
        let mut held = listed.into_iter().filter(|one| one.held).map(|one| one.life);
        return held.find(|life| image::foreign(Path::new(life)));
      }
      Frame::Refused { .. } => return None,
      _ => {}
    }
  }
}

/// The stream of the peer that asks the handover.
type Asker = Framed<<Local as Dialer>::Stream, LinesCodec>;

/// The lives that the daemon of a stream gave at its handover, asked in a protocol, and the stream.
/// The hello names the record of the life that asked the new build, when one did.
async fn handover(
  stream: <Local as Dialer>::Stream,
  protocol: u32,
  from: Option<String>,
) -> Result<(Vec<Handed>, Asker), DaemonError> {
  let mut lines = Framed::new(stream, LinesCodec::new_with_max_length(BOUND));
  let hello = Verb::Hello(Hello { protocol, kind: Kind::Daemon, name: from, role: None });
  let asks = Verb::Handover { monty: Some(world::MONTY.to_owned()) };
  for (id, verb) in [(0, hello), (1, asks)] {
    let request = serde_json::to_string(&Request { id, verb }).map_err(TransportError::from)?;
    lines.send(request).await.map_err(TransportError::from)?;
    loop {
      let heard = lines.next().await.ok_or(DaemonError::Unanswered)?;
      let heard = heard.map_err(TransportError::from)?;
      match serde_json::from_str::<Frame>(&heard).map_err(DaemonError::Unread)? {
        Frame::Reply { answer: Answer::Handed(given), .. } => return Ok((given, lines)),
        Frame::Reply { id: got, .. } if got == id => break,
        Frame::Refused { error, .. } => return Err(error.into()),
        _ => {}
      }
    }
  }
  Err(DaemonError::Unanswered)
}

/// The daemon served from a listener, with the lives that a daemon before it gave: each peer that
/// the transport accepts, until a handover. The listener stops first, then the peer that asked the
/// handover gets the lives, and each other peer closes once that peer is gone.
async fn served<I>(
  identity: &I,
  mut listener: Listener,
  settings: Settings,
  handed: Vec<Handed>,
) -> Result<(), DaemonError>
where
  I: Identity<Stream = Accepted> + Clone + Send + 'static,
{
  // The program as it stands now, before a build replaces it while the daemon runs.
  LazyLock::force(&PROGRAM);
  let log = settings.opening.log.clone();
  let network = Network::listen(&settings, log.as_ref()).await;
  let user = User::of(network.tailnet.as_ref())?;
  let door = match &settings.door {
    Some(file) => Some(Door::open(file, &user.name).await?),
    None => None,
  };
  let (grace, lasting) = (settings.grace, network.tailnet.is_some() || network.cloud.is_some());
  let mut quiet = (!lasting && handed.is_empty()).then(|| Instant::now() + settings.first);
  let (daemon, mut leave, mut empty) = Daemon::spawn(settings, handed, user.name.to_string());
  let mut peers = JoinSet::new();
  let mut stops = heard(log.as_ref());
  let (mut follow, mut seen) = (time::interval(FOLLOW), None);
  let leaving = loop {
    tokio::select! {
      () = stopped(stops.as_mut()) => return stop(&daemon, stops.as_mut(), log.as_ref()).await,
      _ = follow.tick() => seen = followed(seen.as_deref(), log.as_ref()),
      accepted = listener.accept() => match accepted {
        Ok(stream) => {
          peers.spawn(peer(daemon.clone(), identity.clone(), user.clone(), stream));
        }
        Err(no) => report(log.as_ref(), &no),
      },
      arrived = network.arrival() => match arrived {
        Ok(arrival) => {
          peers.spawn(remote(daemon.clone(), arrival));
        }
        Err(no) => report(log.as_ref(), &no),
      },
      knocked = knock(door.as_ref()) => match knocked {
        Ok((stream, ticket)) => {
          peers.spawn(window(daemon.clone(), ticket, stream));
        }
        Err(no) => report(log.as_ref(), &no),
      },
      Some(ended) = peers.join_next() => match ended {
        Ok(Ok(())) => {}
        Ok(Err(no)) => report(log.as_ref(), &no),
        Err(no) => report(log.as_ref(), &no),
      },
      Ok(()) = empty.changed() => {}
      () = until(quiet) => break None,
      leaving = &mut leave => break leaving.ok(),
    }
    // The daemon of this machine ends once it holds no peer and no life for its grace, so no
    // daemon outlives the windows that started it; until its first peer the deadline of its start
    // holds. A daemon on the network serves its doors.
    let idle = !lasting && peers.is_empty() && *empty.borrow();
    quiet = if idle { quiet.or_else(|| Some(Instant::now() + grace)) } else { None };
  };
  drop((listener, network, door));
  // A pipe of Windows keeps its name until the runtime hears the cancel of the connect that the
  // listener left pending, so the daemon turns the runtime once: its end frees its place.
  task::yield_now().await;
  if let Some(Leaving { handed, asker, reply }) = leaving {
    reply.send(Ok(Answer::Handed(handed))).ok();
    asker.closed().await;
  }
  Ok(())
}

/// How often the daemon looks at its program, which a build may replace.
const FOLLOW: Duration = Duration::from_secs(1);

/// The build of the program of the daemon at this look. Once a build replaced the program and it
/// held still since the look before, so the build wrote it whole, the daemon starts it in its own
/// place, as the act upgrade does: each window follows the daemon, and none starts a build.
fn followed(seen: Option<&str>, log: Option<&Log>) -> Option<String> {
  let now = env::current_exe().ok().as_deref().and_then(built);
  if now.is_some()
    && now.as_deref() == seen
    && now != *PROGRAM
    && let Err(no) = newest(None)
  {
    report(log, &format_args!("the new build cannot start: {no}"));
  }
  now
}

/// The user of the machine: by the login of the system, which the local transport proves, and by
/// its name in each life. On the tailnet that name is the login that Tailscale gives this machine,
/// the login by which each other machine of the same person reaches the daemon, so one person is
/// one operator from each machine. A machine that turns the tailnet on later names its user anew.
#[derive(Clone)]
struct User {
  system: Arc<str>,
  name: Arc<str>,
}

impl User {
  fn of(doors: Option<&Doors>) -> Result<Self, TransportError> {
    let system: Arc<str> = own()?.into();
    let name = doors.map_or_else(|| Arc::clone(&system), |doors| Arc::clone(&doors.user));
    Ok(Self { system, name })
  }

  /// The operator that an identity proved, under the name of the user when it is the user.
  fn named(&self, who: Who) -> Who {
    if *who.operator == *self.system { Who { operator: self.name.to_string(), ..who } } else { who }
  }
}

/// One peer of the transport, identified, then served until it leaves.
async fn peer<I: Identity<Stream = Accepted>>(
  daemon: Daemon,
  identity: I,
  user: User,
  stream: Accepted,
) -> Result<(), TransportError> {
  let who = user.named(identity.identify(&stream).await?);
  let granted = fixed(who.role);
  serve(&daemon, stream, who, granted).await
}

/// One peer of the network, identified by Tailscale or by its certificate, upgraded when it came
/// by WebSocket, then served until it leaves, with the role that the access list gives it as it
/// changes.
async fn remote(daemon: Daemon, arrival: Arrival) -> Result<(), TransportError> {
  match arrival {
    Arrival::Tcp(identity, stream) => {
      let who = identity.identify(&stream).await?;
      let granted = identity.roles().follow(&who);
      serve(&daemon, stream, who, granted).await
    }
    Arrival::WebSocket(identity, stream) => {
      let who = identity.identify(&stream).await?;
      let granted = identity.roles().follow(&who);
      serve(&daemon, upgraded(stream).await?, who, granted).await
    }
    Arrival::Tls(identity, stream) => {
      let stream = identity.accept(stream).await?;
      let who = identity.identify(&stream).await?;
      let granted = identity.roles().follow(&who);
      serve(&daemon, stream, who, granted).await
    }
  }
}

/// The next peer of the door of the windows, or never with no door.
async fn knock(door: Option<&Door>) -> Result<(TcpStream, Ticket), TransportError> {
  match door {
    Some(door) => door.accept().await,
    None => future::pending().await,
  }
}

/// One peer of the door of the windows, let in once it gave the token, then served until it
/// leaves.
async fn window(daemon: Daemon, ticket: Ticket, stream: TcpStream) -> Result<(), TransportError> {
  let (stream, who) = ticket.admitted(stream).await?;
  let granted = fixed(who.role);
  serve(&daemon, stream, who, granted).await
}

/// The listeners of the daemon on the address of the machine on the tailnet, each where the
/// settings give a port.
struct Doors {
  identity: Tailscale,
  /// The login of this machine on the tailnet, the name of its user.
  user: Arc<str>,
  tcp: Option<TcpListener>,
  websocket: Option<TcpListener>,
}

/// The doors of the daemon on the network: on the tailnet, and by TLS, each where the operator
/// turns it on and the daemon could listen.
struct Network {
  tailnet: Option<Doors>,
  cloud: Option<(Certified, TcpListener)>,
}

/// A stream of a peer of the network, with the identity of the door that it came by.
enum Arrival {
  Tcp(Tailscale, TcpStream),
  WebSocket(Tailscale, TcpStream),
  Tls(Certified, TcpStream),
}

impl Network {
  /// The doors listening where the settings turn them on. A daemon that cannot listen at one
  /// reports why, and serves without it.
  async fn listen(settings: &Settings, log: Option<&Log>) -> Self {
    let tailnet = match &settings.tailnet {
      Some(tailnet) => Doors::listen(tailnet, log).await,
      None => None,
    };
    let cloud = match &settings.cloud {
      Some(cloud) => match cloud.listen().await {
        Ok(listener) => {
          if let Ok(at) = listener.local_addr() {
            report(log, &format_args!("listens at {at} by TLS"));
          }
          Some((cloud.clone(), listener))
        }
        Err(no) => {
          report(log, &format_args!("no door of TLS: {no}"));
          None
        }
      },
      None => None,
    };
    Self { tailnet, cloud }
  }

  /// The next peer of the network, or never with no door.
  async fn arrival(&self) -> Result<Arrival, TransportError> {
    let cloud = async {
      let Some((identity, listener)) = &self.cloud else { return future::pending().await };
      let stream = listener.accept().await.map_err(TransportError::Accept)?.0;
      Ok(Arrival::Tls(identity.clone(), stream))
    };
    tokio::select! {
      arrival = Doors::arrival(self.tailnet.as_ref()) => arrival,
      arrival = cloud => arrival,
    }
  }
}

impl Doors {
  /// The doors listening on the first address of the machine on the tailnet, an address of IPv4
  /// before one of IPv6. A daemon that cannot listen there reports why, and serves the machine
  /// alone.
  async fn listen(tailnet: &Tailnet, log: Option<&Log>) -> Option<Self> {
    let opened = async {
      let mut ips = tailnet.identity.addresses().await?;
      ips.sort_by_key(IpAddr::is_ipv6);
      let ip = *ips.first().ok_or(TransportError::Tailless)?;
      let user = tailnet.identity.login(ip).await?.into();
      let door = async |port: Option<u16>| match port {
        Some(port) => Tcp::new(SocketAddr::new(ip, port)).listen().await.map(Some),
        None => Ok(None),
      };
      let (tcp, websocket) = (door(tailnet.ports.tcp).await?, door(tailnet.ports.websocket).await?);
      for (name, one) in [("TCP", &tcp), ("WebSocket", &websocket)] {
        if let Some(at) = one.as_ref().and_then(|one| one.local_addr().ok()) {
          report(log, &format_args!("listens on the tailnet at {at} by {name}"));
        }
      }
      Ok::<_, TransportError>(Self { identity: tailnet.identity.clone(), user, tcp, websocket })
    };
    opened.await.inspect_err(|no| report(log, &format_args!("no door on the tailnet: {no}"))).ok()
  }

  /// The next peer of the tailnet, with the identity that says who it is, or never with no door.
  async fn arrival(doors: Option<&Self>) -> Result<Arrival, TransportError> {
    let Some(doors) = doors else { return future::pending().await };
    let identity = doors.identity.clone();
    Ok(tokio::select! {
      stream = accepted(doors.tcp.as_ref()) => Arrival::Tcp(identity, stream?),
      stream = accepted(doors.websocket.as_ref()) => Arrival::WebSocket(identity, stream?),
    })
  }
}

async fn accepted(listener: Option<&TcpListener>) -> Result<TcpStream, TransportError> {
  match listener {
    Some(listener) => Ok(listener.accept().await.map_err(TransportError::Accept)?.0),
    None => future::pending().await,
  }
}

/// A report of the daemon that no model reads, to the log of the opening, or to stderr.
fn report(log: Option<&Log>, what: &dyn Display) {
  match log {
    Some(Log(tell)) => tell(&format!("furb host: {what}")),
    None => eprintln!("furb host: {what}"),
  }
}

/// The door of a peer to the task that owns the lives.
#[derive(Clone)]
struct Daemon {
  asks: mpsc::UnboundedSender<Asked>,
  /// The home folder that the welcome of a peer tells.
  home: Option<PathBuf>,
}

type Replied = oneshot::Sender<Result<Answer, ProtocolError>>;

/// The door of a peer that lives in the process of the daemon, as a kit of a session does: it says
/// its verbs as a peer of a transport does, with an outbox of its own, and holds the task that owns
/// the lives no longer than the daemon does.
#[derive(Clone)]
pub(crate) struct Inside(mpsc::WeakUnboundedSender<Asked>);

impl Inside {
  /// The answer to a verb of the peer, or the refusal that the daemon stopped.
  pub(crate) async fn answer(
    &self,
    peer: &Peer,
    verb: Verb,
    outbox: &Outbox,
  ) -> Result<Answer, ProtocolError> {
    let asks = self.0.upgrade().ok_or(ProtocolError::Stopped)?;
    // A peer of the process of the daemon says no hello, so it hears no home.
    Daemon { asks, home: None }.answer(peer, verb, outbox).await
  }
}

/// What the task that owns the lives hears.
enum Asked {
  /// A verb of the daemon, from a peer.
  Verb { peer: Peer, verb: Box<Verb>, outbox: Outbox, reply: Replied },
  /// The handle of a life, for a verb of that life.
  Life { life: String, reply: oneshot::Sender<Result<(LifeHandle, Option<String>), ProtocolError>> },
  /// A window whose peer is gone.
  Left { life: String, outbox: Outbox },
  /// A life whose thread told its end, in one of its births, with the fault that ended it.
  Ended { life: String, born: u64, fault: Option<String> },
  /// A life that told its cards, or a record whose index of the threads the daemon made.
  Carded { life: String },
  /// How far the index of a record stands, in thousandths.
  Indexing { life: String, done: u64 },
  /// A life that stalled, in one of its births: each open act, and the notice.
  Stalled { life: String, born: u64, acts: Vec<Open>, notice: String },
  /// An ask of the system to stop: each life ends with its image, then the task replies.
  Stop(oneshot::Sender<()>),
  /// A change of the user config, after which each life stands again.
  Restand,
  /// What a site sent in the project of a record, with what the life of the record holds now.
  History { life: String, site: String, held: Vec<Sent>, reply: oneshot::Sender<Vec<Sent>> },
  /// The handover of an ask of a round, once no life runs a command that it ran at that ask.
  Settled(u64),
}

/// A handover that waits: the peer that asks it, its reply, the round of its ask, which a wait of
/// an earlier ask does not end, and the Monty of its build when it is not the one of this build.
struct Settling {
  asker: Outbox,
  reply: Replied,
  round: u64,
  monty: Option<String>,
}

/// The handover as the listener takes it: the lives to give, the peer that asked them, and its
/// reply.
struct Leaving {
  handed: Vec<Handed>,
  asker: Outbox,
  reply: Replied,
}

impl Daemon {
  /// The task that owns the lives started, with the lives that a daemon before it gave, and what
  /// it says to the listener at a handover.
  fn spawn(
    settings: Settings,
    handed: Vec<Handed>,
    user: String,
  ) -> (Self, oneshot::Receiver<Leaving>, watch::Receiver<bool>) {
    let (asks, heard) = mpsc::unbounded_channel();
    let (leave, leaving) = oneshot::channel();
    let (empty, emptied) = watch::channel(handed.is_empty());
    let changes = settings.roles().map(Roles::changes);
    // The welcome tells the home from which the World of each life tells its paths.
    let home = settings.opening.home.clone().map(PathBuf::from).or_else(home_folder);
    let (index, records) = mpsc::unbounded_channel();
    let log = settings.opening.log.clone();
    tokio::spawn(indexed(records, asks.downgrade(), log));
    let (checkouts, asked) = mpsc::unbounded_channel();
    tokio::spawn(git::answered(asked));
    let mut lives = Lives {
      told: Told::default(),
      indexing: HashSet::new(),
      index,
      checkouts,
      faults: HashMap::new(),
      changes,
      members: Members::default(),
      user,
      settings,
      held: HashMap::new(),
      asks: asks.downgrade(),
      born: 0,
      leave,
      views: Views::default(),
      empty,
      settling: None,
      rounds: 0,
    };
    lives.members.set(lives.operators());
    lives.adopt(handed);
    tokio::spawn(lives.kept(heard));
    (Self { asks, home }, leaving, emptied)
  }

  /// What the task that owns the lives answers.
  /// What the peer sent in the project of a record: what a live life of the record holds now first,
  /// since its cards tell it later, then the history that the daemon reads from the cards.
  async fn history(&self, peer: &Peer, life: String) -> Result<Answer, ProtocolError> {
    let held = match self.asked(|reply| Asked::Life { life: life.clone(), reply }).await? {
      Ok((handle, _)) => match handle.send(Command::Sent).await {
        Ok(Reply::Sent(sent)) => sent,
        _ => Vec::new(),
      },
      Err(_) => Vec::new(),
    };
    let site = site(peer).unwrap_or_else(|| OPERATOR.to_owned());
    Ok(Answer::History(self.asked(|reply| Asked::History { life, site, held, reply }).await?))
  }

  async fn asked<T>(
    &self,
    asked: impl FnOnce(oneshot::Sender<T>) -> Asked,
  ) -> Result<T, ProtocolError> {
    let (reply, replied) = oneshot::channel();
    if self.asks.send(asked(reply)).is_err() {
      return Err(ProtocolError::Stopped);
    }
    replied.await.or(Err(ProtocolError::Stopped))
  }

  /// Each life ended with its image, as an ask of the system to stop wants, once the task that
  /// owns the lives ends.
  async fn stop(&self) {
    // A task that is gone holds no life, so nothing is left to end.
    self.asked(Asked::Stop).await.ok();
  }
}

impl Host for Daemon {
  fn home(&self) -> Option<PathBuf> {
    self.home.clone()
  }

  async fn answer(
    &self,
    peer: &Peer,
    mut verb: Verb,
    outbox: &Outbox,
  ) -> Result<Answer, ProtocolError> {
    if let Some(life) = verb.life_mut() {
      *life = records::key(life);
    }
    if let Verb::History { life } = &verb {
      return self.history(peer, life.clone()).await;
    }
    if let Verb::Ended { life, act } = verb {
      let (handle, _) = self.asked(|reply| Asked::Life { life: life.clone(), reply }).await??;
      return awaited(&handle, life, act).await;
    }
    match routed(verb) {
      Routed::Life(life, command) => {
        let command = match site(peer) {
          Some(site) => command.by(site),
          None => command,
        };
        let (handle, config) =
          self.asked(|reply| Asked::Life { life: life.clone(), reply }).await??;
        if let Command::Configure(change) = &command {
          signed(change, config.as_deref().map(Path::new), outbox).await?;
        }
        // Subscribe before the first page so no change can fall between them.
        let read = match (&command, &outbox.reading) {
          (Command::Thread { thread, reach, .. }, Some(until)) => {
            Some((handle.told(), thread.clone(), reach.limit, until.clone()))
          }
          _ => None,
        };
        let reply = handle.send(command).await?;
        if let (Some((heard, thread, limit, until)), Reply::Page(page)) = (read, &reply) {
          let read = Read { handle, heard, outbox: outbox.clone(), life, thread, limit };
          tokio::spawn(read.told(page.clone(), until));
        }
        Ok(reply.into())
      }
      Routed::Daemon(verb) => {
        let (peer, outbox, verb) = (peer.clone(), outbox.clone(), Box::new(verb));
        self.asked(|reply| Asked::Verb { peer, verb, outbox, reply }).await?
      }
    }
  }
}

/// An act as the life folds it once it is done: at once when it is done, else at the event of it
/// that the fold gives done. The receiver of the events is made before the first read of the fold,
/// so no done falls between the two, and a receiver that lags reads the fold again.
async fn awaited(handle: &LifeHandle, life: String, act: String) -> Result<Answer, ProtocolError> {
  let mut heard = handle.told();
  loop {
    let reply = handle.send(Command::Folded { id: act.clone() }).await?;
    if let Reply::Acts(folded) = &reply
      && folded.iter().all(view::Act::done)
    {
      return Ok(reply.into());
    }
    loop {
      match heard.recv().await {
        Ok((_, event)) => match &*event {
          Event::Act(one) if *one.id == *act => break,
          Event::Ended(_) => return Err(ProtocolError::Closed { life }),
          _ => {}
        },
        Err(RecvError::Lagged(_)) => break,
        Err(RecvError::Closed) => return Err(ProtocolError::Closed { life }),
      }
    }
  }
}

/// The site that a peer speaks as: a skill by its name, a window as its operator by his login, and
/// none for any other peer, which speaks as the life itself.
fn site(peer: &Peer) -> Option<String> {
  match (peer.kind, &peer.name) {
    (Kind::Skill, Some(name)) => Some(kits::speaker(name)),
    (Kind::Window, _) => Some(format!("{OPERATOR}/{}", peer.operator)),
    _ => None,
  }
}

/// Where a verb goes: to a life, as the command that the life runs, or to the daemon.
enum Routed {
  Life(String, Command),
  Daemon(Verb),
}

fn routed(verb: Verb) -> Routed {
  let (life, command) = match verb {
    Verb::Get { life, act } => (life, Command::Get { id: act }),
    Verb::Peek { life, act } => (life, Command::Peek { id: act }),
    Verb::Transcript { life, on, of } => (life, Command::Transcript { on, of }),
    Verb::Turns { life, on } => (life, Command::Turns { on }),
    Verb::Program { life, on } => (life, Command::Program { on }),
    Verb::Standing { life } => (life, Command::Standing),
    Verb::Filled { life, act } => (life, Command::Filled { id: act }),
    Verb::Cwd { life, on } => (life, Command::Cwd { on }),
    Verb::Inspect { life, name, on } => (life, Command::Inspect { name, on }),
    Verb::Pending { life } => (life, Command::Pending),
    Verb::Prompt { life, shape, message, to, on } => {
      (life, Command::Prompt { shape, message, to, on })
    }
    Verb::Answer { life, act, line } => (life, Command::Answer { id: act, line }),
    Verb::Pause { life, act, why } => (life, Command::Pause { id: act, why }),
    Verb::Wake { life, act } => (life, Command::Wake { id: act }),
    Verb::Cancel { life, act, why } => (life, Command::Cancel { id: act, why }),
    Verb::Run { life, word, on } => (life, Command::Rung { word, on }),
    Verb::Close { life, act, value } => (life, Command::Close { id: act, value }),
    Verb::Names { life, on } => (life, Command::Names { on }),
    Verb::Roster { life, roster } => (life, Command::Roster(roster)),
    Verb::Config { life, config } => (life, configured(config)),
    Verb::Image { life, name, data } => (life, Command::Image { name, data }),
    Verb::Picture { life, source } => (life, Command::Picture { source }),
    Verb::Plays { life } => (life, Command::Plays),
    Verb::Seen { life, about } => (life, Command::Seen { about }),
    Verb::Resolve { life, thread } => (life, Command::Resolve { thread }),
    Verb::Revert { life, writes, on } => (life, Command::Revert { writes, on }),
    Verb::Queue { life, entry, shape, message, on } => {
      (life, Command::Queue { entry, shape, message, on })
    }
    Verb::Unqueue { life, entry } => (life, Command::Unqueue { entry }),
    Verb::Queued { life, on } => (life, Command::Queued { on }),
    Verb::Desk { life, notices } => (life, Command::Desk { notices }),
    Verb::Threads { life, on, at, read } => (life, Command::Threads { on, at, read, site: None }),
    Verb::Rail { life, hidden, at } => (life, Command::Rail { hidden, at }),
    Verb::Ladder { life, on, at, opened, owed, taken, shown } => {
      (life, Command::Ladder { on, at, opened, owed, taken, shown })
    }
    Verb::AsOf { life, at } => (life, Command::AsOf { at }),
    Verb::Thread { life, thread, before, limit, at } => {
      (life, Command::Thread { thread, reach: Reach { before, limit }, at })
    }
    Verb::Moments { life, on } => (life, Command::Moments { on }),
    Verb::Tracks { life } => (life, Command::Tracks),
    other => return Routed::Daemon(other),
  };
  Routed::Life(life, command)
}

/// The command of a life that a verb on its configs comes to.
fn configured(config: Config) -> Command {
  match config {
    Config::Get => Command::Settings,
    Config::Set { key, value, layer } => Command::Configure(Change { key, value, layer }),
  }
}

impl From<Reply> for Answer {
  fn from(reply: Reply) -> Self {
    match reply {
      Reply::Done => Self::Done,
      Reply::Act(id) => Self::Act(id),
      Reply::Value(value) => Self::Value(value),
      Reply::Values(values) => Self::Values(values),
      Reply::Inspected { kind, repr, value } => Self::Inspected { kind, repr, value },
      Reply::Desk(desk) => Self::Desk(desk),
      Reply::Threads(threads) => Self::Threads(threads),
      Reply::Rail(threads) => Self::Rail(threads),
      Reply::Ladder(rungs) => Self::Ladder(rungs),
      Reply::Acts(acts) => Self::Acts(acts),
      Reply::Moments(moments) => Self::Moments(moments),
      Reply::Tracks(tracks) => Self::Tracks(tracks),
      Reply::Page(page) | Reply::Retold(page, _) => Self::Page(page),
      Reply::Sent(sent) => Self::History(sent),
      Reply::Skills(skills) => Self::Skills(skills),
    }
  }
}

/// What an open names of the life that it makes: its folder, the actor, the roster, the
/// skills, the folder of the settings of the user and the claude command line that its peer
/// chose, and the peer that answers its models, when one does. A choice that is unsaid takes the
/// one of the settings of the daemon, and an actor or a roster that both leave unsaid takes the
/// one that the record of the life stood on last, as [`Opening`] says.
#[derive(Clone, Default)]
struct Birth {
  cwd: String,
  actor: Option<String>,
  roster: Option<Vec<String>>,
  skills: Option<bool>,
  config: Option<String>,
  claude: Option<String>,
  answerer: Option<Answerer>,
  holder: Option<Holder>,
}

/// The peer that attaches the life that it opens, and the place in the log that it hears from.
#[derive(Clone)]
struct Holder {
  peer: Peer,
  outbox: Outbox,
  from: Seq,
}

/// The lives of the daemon, each under the path of its record, which one task owns: the count of
/// the births of a life, where the task tells the listener of a handover, and the views that the
/// skills of the lives serve.
struct Lives {
  settings: Settings,
  /// The name of the user of the machine, the first member of each life.
  user: String,
  /// The access list of the tailnet as it changes, when there is a tailnet.
  changes: Option<watch::Receiver<Access>>,
  /// The home of the members that each life shares, which a change of the access list sets.
  members: Members,
  held: HashMap<String, Held>,
  asks: mpsc::WeakUnboundedSender<Asked>,
  born: u64,
  leave: oneshot::Sender<Leaving>,
  views: Views,
  /// Whether the daemon holds no life, which the listener reads to end the daemon.
  empty: watch::Sender<bool>,
  /// The handover that a peer asked, while it waits for the commands in flight.
  settling: Option<Settling>,
  /// How many handovers peers asked.
  rounds: u64,
  /// The cards that the daemon told to the peers that asked them.
  told: Told,
  /// Each record that the daemon sent to the task that makes the index of its threads, so no
  /// record goes there twice: a record whose index cannot be made is not asked again.
  indexing: HashSet<String>,
  index: mpsc::UnboundedSender<String>,
  /// The asks of the task that reads the changes of each checkout, one read of a folder at a time.
  checkouts: mpsc::UnboundedSender<git::Ask>,
  /// The fault that ended the last life of each record, until its next open: a peer that heard
  /// the answer to its open cannot know when the open failed, so each verb that it says after
  /// hears why, as a verb that waited for the open does.
  faults: HashMap<String, Faulted>,
}

/// The end of a life that a fault ended: the fault, and the life itself until a window detaches
/// it, which answers each view of what it told, read only, as a record that no life opens shows
/// its facts, and refuses each other verb with the fault.
struct Faulted {
  why: String,
  life: Option<LifeHandle>,
}

/// The second of the epoch of the last write of a record, when the disk holds it.
fn used(life: &str) -> Option<u64> {
  let modified = fs::metadata(life).and_then(|held| held.modified()).ok()?;
  modified.duration_since(UNIX_EPOCH).ok().map(|since| since.as_secs())
}

/// The models that the catalog of an opening offers, read on a thread that may block, since the
/// catalog may ask the claude command line, then told to the peer that asked.
async fn models(opening: Opening, reply: Replied) {
  reply.send(offered(opening).await).ok();
}

/// The models that the catalog of an opening offers.
async fn offered(opening: Opening) -> Result<Answer, ProtocolError> {
  let offered = spawn_blocking(move || {
    opening.catalog()?.offered().map_err(|no| Fault::refused(no.to_string()))
  })
  .await;
  match offered {
    Ok(Ok(models)) => Ok(Answer::Models(models.iter().map(model).collect())),
    Ok(Err(fault)) => Err(ProtocolError::Refused { why: fault.to_string() }),
    Err(no) => Err(ProtocolError::Refused { why: format!("the catalog gave no models: {no}") }),
  }
}

/// The accounts of the claude command line that the configs of an opening give, with their limits,
/// read on a thread that may block, since they stand in files, then told to the peer that asked.
async fn accounts(opening: Opening, reply: Replied) {
  let read = spawn_blocking(move || {
    let config = opening.config.as_deref().map(Path::new);
    Catalog::accounts(Path::new(&opening.directory), config).map(claude::standings)
  })
  .await;
  let answer = match read {
    Ok(Ok(standings)) => Ok(Answer::Accounts(standings.into_iter().map(account).collect())),
    Ok(Err(no)) => Err(ProtocolError::Refused { why: no.to_string() }),
    Err(no) => Err(ProtocolError::Refused { why: format!("the accounts were not read: {no}") }),
  };
  reply.send(answer).ok();
}

/// An account as a peer reads it.
fn account(one: claude::Standing) -> Account {
  let used = |(window, share, resets)| Used { window, percent: hundredths(share), resets };
  Account { name: one.name, windows: one.windows.into_iter().map(used).collect(), until: one.until }
}

/// The hundredths of a share, rounded to the nearest, 100 at most.
fn hundredths(share: f64) -> u32 {
  (0..=100).rev().find(|one| f64::from(*one) <= share.mul_add(100.0, 0.5)).unwrap_or_default()
}

/// How many files of a folder the daemon gives at most, so the walk of a folder as large as a disk
/// ends in a moment.
const FILES: usize = 20_000;

/// The files of a folder, walked on a thread that may block, then told to the peer that asked.
async fn files(folder: PathBuf, reply: Replied) {
  let walked = spawn_blocking(move || walked(&folder)).await;
  let answer = walked.map(Answer::Files).map_err(|no| ProtocolError::Refused {
    why: format!("the files of the folder were not walked: {no}"),
  });
  reply.send(answer).ok();
}

/// The files of a folder and of each folder in it, by name, dot files too, less what an ignore
/// file of git leaves out, the folder `.git` and the records of the sessions of furb, at most
/// [`FILES`] of them.
fn walked(folder: &Path) -> Files {
  let walk = WalkBuilder::new(folder)
    .hidden(false)
    .require_git(false)
    .sort_by_file_name(Ord::cmp)
    .filter_entry(|one| one.file_name() != ".git" && !one.path().ends_with(".furb/sessions"))
    .build();
  let mut paths = Vec::new();
  // An entry that cannot be read names no file that a mention can take.
  for entry in walk.flatten().filter(|one| one.file_type().is_some_and(|kind| kind.is_file())) {
    if paths.len() == FILES {
      return Files { paths, more: true };
    }
    if let Ok(path) = entry.path().strip_prefix(folder) {
      let parts = path.components().map(|one| one.as_os_str().to_string_lossy());
      paths.push(parts.collect::<Vec<_>>().join("/"));
    }
  }
  Files { paths, more: false }
}

/// A model of the catalog, as the protocol says it.
fn model(one: &world::Model) -> Model {
  let efforts = one.efforts();
  let effort = catalog::clamp(&efforts, catalog::LEVEL).map(str::to_owned);
  let efforts = efforts.into_iter().map(str::to_owned).collect();
  Model { name: one.name().to_owned(), efforts, effort, window: one.window(), images: one.sees() }
}

/// The index of the threads of each record that the daemon asks, made one at a time on a thread
/// that may block, so the fold of a large record holds back no verb and no second fold, then the
/// daemon told, which tells the cards of the record again. The daemon hears how far each index
/// stands at most four times each second, and once whole before its cards.
async fn indexed(
  mut records: mpsc::UnboundedReceiver<String>,
  asks: mpsc::WeakUnboundedSender<Asked>,
  log: Option<Log>,
) {
  while let Some(life) = records.recv().await {
    let (record, weak, named) = (PathBuf::from(&life), asks.clone(), life.clone());
    let fold = move || {
      let mut last = None::<Instant>;
      let mut told = |done| {
        if done >= opens::WHOLE || last.is_some_and(|at| at.elapsed() < opens::PACE) {
          return;
        }
        last = Some(Instant::now());
        if let Some(asks) = weak.upgrade() {
          asks.send(Asked::Indexing { life: named.clone(), done }).ok();
        }
      };
      cards::folded(&record, &mut told)
    };
    let folded = spawn_blocking(fold).await;
    let Some(sends) = asks.upgrade() else { return };
    sends.send(Asked::Indexing { life: life.clone(), done: opens::WHOLE }).ok();
    match folded {
      Ok(Ok(())) => {}
      Ok(Err(no)) => {
        report(log.as_ref(), &format_args!("{life} has no index of its threads: {no}"));
      }
      Err(no) => report(log.as_ref(), &format_args!("{life} has no index of its threads: {no}")),
    }
    sends.send(Asked::Carded { life }).ok();
  }
}

/// The next change of the access list, or never when there is no list.
async fn changed(changes: Option<&mut watch::Receiver<Access>>) -> Option<()> {
  match changes {
    Some(changes) => changes.changed().await.ok(),
    None => future::pending().await,
  }
}

/// The sign-in of codex that a change of its provider asks, driven on this machine: a cancel when
/// the change turns codex off, and, when it turns codex on, a sign-in that waits for the browser,
/// whose state the window hears at each change. It ends with the sign-in, and is refused when the
/// operator cancels the sign-in or it fails.
async fn signed(
  change: &Change,
  config: Option<&Path>,
  outbox: &Outbox,
) -> Result<(), ProtocolError> {
  if change.key != ["providers", "codex"] {
    return Ok(());
  }
  match change.value {
    Some(Value::Bool(false)) => login::cancel(Provider::Codex, config),
    Some(Value::Bool(true)) => return signing(config, outbox, Login::Codex, false).await,
    _ => {}
  }
  Ok(())
}

/// The sign-in of a provider of the user of the machine that a peer asked, answered once it ends:
/// once it connects, each life stands again, so each project offers its models, and the answer
/// gives the models that the catalog of the opening offers now. A sign-in of codex also turns codex
/// on in the config that gives its key, else in the user config, checked against the catalog of the
/// folder of the opening, since codex serves no project that turns it off. A key of `OpenRouter`
/// turns its provider on by itself.
#[expect(
  clippy::too_many_arguments,
  reason = "the sign-in takes the opening whose catalog it checks, its provider, the kind of sign-in, the outbox that tells its steps, the asks of the daemon that stand each life again, and the reply"
)]
async fn signed_in(
  opening: Opening,
  asked: Login,
  device: bool,
  outbox: Outbox,
  asks: mpsc::WeakUnboundedSender<Asked>,
  reply: Replied,
) {
  let answer = async {
    let config = opening.config.clone().map(PathBuf::from);
    signing(config.as_deref(), &outbox, asked, device).await?;
    if asked == Login::Codex {
      let key = vec!["providers".to_owned(), "codex".to_owned()];
      let layers = Layers::new(changes::homed(&opening.directory), config);
      let refused = |no: world::config::Error| ProtocolError::Refused { why: no.to_string() };
      // A project that turned codex off turns it on again, since its layer wins over the user.
      let given = layers.get().map_err(refused)?.into_iter().find(|one| one.key == key);
      let layer = given.and_then(|one| one.layer).unwrap_or(Layer::User);
      let change = Change { key, value: Some(Value::Bool(true)), layer: Some(layer) };
      layers.set(change).await.map_err(refused)?;
    }
    if let Some(asks) = asks.upgrade() {
      asks.send(Asked::Restand).ok();
    }
    offered(opening).await
  };
  reply.send(answer.await).ok();
}

/// A sign-in of a provider, started unless one runs or the account is connected, from a device
/// when the person is not at this machine, told to the window from the state that it shows now
/// until the state ends it.
async fn signing(
  config: Option<&Path>,
  outbox: &Outbox,
  asked: Login,
  device: bool,
) -> Result<(), ProtocolError> {
  let refused = |why: &str| ProtocolError::Refused { why: why.to_owned() };
  let told = |state: &SignIn| {
    let frame = Frame::SignIn {
      provider: asked,
      state: state.state().to_owned(),
      url: state.url().map(str::to_owned),
      code: state.code().map(str::to_owned),
      message: state.message().map(str::to_owned),
    };
    outbox.send(frame).ok();
  };
  let mut states = login::subscribe(provider(asked), config);
  // A start that fails publishes its failure in the watch, which the loop below reads.
  login::refresh(provider(asked), config)
    .and_then(|state| match state {
      SignIn::Disconnected | SignIn::NeedsLogin(_) | SignIn::Failed(_) | SignIn::Canceled => {
        login::begin(provider(asked), config, device)
      }
      running => Ok(running),
    })
    .ok();
  // A held credential that its provider refuses asks for a new sign-in, which starts at once, once.
  let mut paged = false;
  loop {
    let state = states.borrow_and_update().clone();
    told(&state);
    match state {
      SignIn::Connected => return Ok(()),
      SignIn::Waiting { .. } | SignIn::Connecting => {
        paged |= matches!(state, SignIn::Waiting { .. });
        states.changed().await.or(Err(ProtocolError::Stopped))?;
      }
      SignIn::NeedsLogin(_) if !paged => {
        paged = true;
        login::begin(provider(asked), config, device).ok();
      }
      SignIn::Canceled => return Err(refused("the sign-in was canceled")),
      SignIn::NeedsLogin(why) | SignIn::Failed(why) => return Err(refused(&why)),
      SignIn::Disconnected => return Err(refused("the sign-in ended with no account")),
    }
  }
}

/// The provider of the World that a sign-in of the wire names.
fn provider(asked: Login) -> Provider {
  match asked {
    Login::Codex => Provider::Codex,
    Login::OpenRouter => Provider::OpenRouter,
  }
}

/// A life of the daemon: its handle, its folder, the folder of its configs when it has one, its
/// birth, its stage, and the peer that answers its models, when one does.
struct Held {
  handle: LifeHandle,
  cwd: String,
  config: Option<String>,
  born: u64,
  stage: Stage,
  answerer: Option<Answerer>,
}

/// A life lives under its holders, or ends, with each open that waits for its end to open it
/// again, in its folder.
enum Stage {
  Living(Holders),
  Ending(Vec<(Birth, Replied)>),
}

impl Lives {
  /// The task: each ask in turn, and the end of each life whose grace passed, until a handover or
  /// until each door of the daemon is gone.
  async fn kept(mut self, mut heard: mpsc::UnboundedReceiver<Asked>) {
    loop {
      let asked = tokio::select! {
        asked = heard.recv() => asked,
        () = until(self.due()) => {
          self.expire();
          continue;
        }
        Some(()) = changed(self.changes.as_mut()) => {
          self.members.set(self.operators());
          self.restand();
          continue;
        }
      };
      match asked {
        None => return,
        // The program that asks last takes the place of the daemon: the one that asked before it,
        // a build older than its own, hears that the daemon stops, and ends. One handover waits,
        // for the commands in flight at the last ask.
        Some(Asked::Verb { peer, verb, outbox, reply })
          if matches!(*verb, Verb::Handover { .. }) =>
        {
          self.rounds += 1;
          let named = if let Verb::Handover { monty } = *verb { monty } else { None };
          let monty = named.filter(|one| one.as_str() != world::MONTY);
          let asked = Settling { asker: outbox, reply, round: self.rounds, monty: monty.clone() };
          if let Some(before) = self.settling.replace(asked) {
            before.reply.send(Err(ProtocolError::Stopped)).ok();
          }
          self.settle(peer.name.as_deref(), self.rounds, monty);
        }
        Some(Asked::Settled(round)) => {
          if let Some(asked) = self.settling.take_if(|one| one.round == round) {
            return self.handover(asked);
          }
        }
        Some(asked) => self.heard(asked),
      }
      let empty = self.held.is_empty();
      self.empty.send_if_modified(|was| mem::replace(was, empty) != empty);
    }
  }

  /// Each life that lives told to stand again, so that its roster names the members that the
  /// access list names now.
  fn restand(&self) {
    for held in self.held.values() {
      if matches!(held.stage, Stage::Living(_)) {
        let handle = held.handle.clone();
        tokio::spawn(async move { handle.send(Command::Stand).await.ok() });
      }
    }
  }

  fn heard(&mut self, asked: Asked) {
    match asked {
      Asked::Verb { peer, verb, outbox, reply } => self.verb(peer, *verb, &outbox, reply),
      Asked::Life { life, reply } => {
        let found = self.held.get(&life).map(|held| (held.handle.clone(), held.config.clone()));
        let found = found.or_else(|| Some((self.faults.get(&life)?.life.clone()?, None)));
        let fault = self.faults.get(&life).map(|one| LifeError::Refused(one.why.clone()).into());
        reply.send(found.ok_or_else(|| fault.unwrap_or(ProtocolError::Closed { life }))).ok();
      }
      Asked::Left { life, outbox } => {
        if self.views.left(&life, &outbox) {
          self.served(&life);
        }
        if let Ok((_, holders)) = living(&mut self.held, &life)
          && holders.detach(&outbox)
        {
          holders.present(&life);
          self.carded(&life);
        }
      }
      Asked::Carded { life } => self.carded(&life),
      Asked::Indexing { life, done } => {
        if self.told.watched() {
          self.told.indexing(&life, done);
        }
      }
      Asked::Stop(reply) => self.stop(reply),
      // The task hands the lives over before it hears an ask, since the handover ends it.
      Asked::Settled(_) => {}
      Asked::Restand => self.restand(),
      Asked::History { life, site, held, reply } => {
        reply.send(self.history(&life, &site, held)).ok();
      }
      Asked::Ended { life, born, fault } => self.ended(&life, born, fault),
      Asked::Stalled { life, born, acts, notice } => {
        if let Some(Held { born: now, stage: Stage::Living(holders), .. }) = self.held.get(&life)
          && *now == born
        {
          holders.tell(&Frame::Stalled { life, acts, notice });
        }
      }
    }
  }

  #[expect(clippy::too_many_lines, reason = "the match gives each verb of the daemon its arm")]
  #[expect(
    clippy::too_many_arguments,
    reason = "each verb takes the peer that asked it, the verb, the outbox of the peer, and the reply that it answers"
  )]
  fn verb(&mut self, peer: Peer, verb: Verb, outbox: &Outbox, reply: Replied) {
    let answer = match verb {
      Verb::Open { life, cwd, actor, roster, skills, config, claude, answers, attach } => {
        let answerer = answers.then(|| Answerer::new(life.clone(), outbox.clone()));
        let holder = attach.map(|from| Holder { peer, outbox: outbox.clone(), from });
        let cwd = cwd.unwrap_or_default();
        let birth = Birth { cwd, actor, roster, skills, config, claude, answerer, holder };
        return self.open(life, birth, reply);
      }
      Verb::List { config } => Ok(Answer::Lives(self.listed(config))),
      Verb::Projects { config } => Ok(Answer::Projects(self.projects(config))),
      Verb::Models { cwd, config, claude } => {
        tokio::spawn(models(self.offering(cwd, config, claude), reply));
        return;
      }
      Verb::Accounts { cwd, config } => {
        tokio::spawn(accounts(self.offering(cwd, config, None), reply));
        return;
      }
      Verb::Files { cwd } => {
        tokio::spawn(files(changes::homed(&cwd), reply));
        return;
      }
      Verb::Changes { cwd, path } => {
        // The task ends with the daemon, and then no peer waits for an answer.
        self.checkouts.send(git::Ask { folder: changes::homed(&cwd), path, reply }).ok();
        return;
      }
      Verb::Cards => Ok(Answer::Cards(self.cards(outbox))),
      Verb::Skills { life } => Ok(Answer::Skills(self.skills(&life))),
      Verb::Attach { life, from } => self.attach(&life, from, peer, outbox),
      Verb::Detach { life } => self.detach(&life, outbox),
      Verb::Pin { life, holder } => self.pin(&life, holder),
      Verb::Unpin { life, holder } => self.unpin(&life, holder),
      Verb::End { life, cancel } => {
        let halt = cancel.then(|| site(&peer).map_or(Command::Halt, |one| Command::Halt.by(one)));
        self.end(&life, halt, outbox)
      }
      Verb::Delete { life } => return self.delete(life, outbox, reply),
      Verb::Presence { life } => {
        living(&mut self.held, &life).map(|(_, holders)| Answer::Presence(holders.presence()))
      }
      Verb::Writes { life, draft } => self.writes(&life, draft, outbox),
      Verb::Answered { life, ask, turn, why, failure } => self.answerer(&life).and_then(|one| {
        let turn = if let Some(turn) = turn {
          parsed(&turn.to_string()).map_err(|fault| fault.to_string().into())
        } else {
          let why = why.unwrap_or_else(|| "the window gave no turn".to_owned());
          Err(Failed { why, failure })
        };
        one.answered(outbox, ask, turn).map(|()| Answer::Done)
      }),
      Verb::Wrote { life, ask, text, thinking, bill } => {
        let wrote = |one: &Answerer| {
          // The life may end the reply at this text, so the bill that counts it comes first.
          if let Some(bill) = bill {
            one.billed(outbox, ask, bill)?;
          }
          one.wrote(outbox, ask, &text, &thinking)
        };
        self.answerer(&life).and_then(wrote).map(|()| Answer::Done)
      }
      Verb::SignIn { provider: asked, cwd, device } => {
        let opening = self.offering(cwd, None, None);
        let asks = self.asks.clone();
        tokio::spawn(signed_in(opening, asked, device, outbox.clone(), asks, reply));
        return;
      }
      Verb::CancelSignIn { provider: asked } => {
        login::cancel(provider(asked), self.settings.opening.config.as_deref().map(Path::new));
        Ok(Answer::Done)
      }
      Verb::ViewMount(mount) => self.mount(mount, &peer, outbox),
      Verb::ViewEvent(event) => self.views.event(event, outbox).map(|()| Answer::Done),
      Verb::ViewDispose(dispose) => self.views.dispose(&dispose, outbox).map(|()| Answer::Done),
      Verb::ViewTree(tree) => self.views.tree(tree, outbox).map(|()| Answer::Done),
      Verb::ViewEffect(effect) => self.views.effect(effect, outbox).map(|()| Answer::Done),
      // The door refuses a second hello, and each verb of a life goes to its life.
      other => Err(ProtocolError::Refused { why: format!("the daemon holds no verb {other:?}") }),
    };
    reply.send(answer).ok();
  }

  /// The life of a record opened in a folder, when none is given the checkout whose sessions hold
  /// the record, else the folder of the record, unless it lives. An open of a life that ends waits
  /// for its end, then opens it again.
  fn open(&mut self, life: String, mut birth: Birth, reply: Replied) {
    let record = Path::new(&life);
    if !record.is_absolute() {
      reply.send(Err(ProtocolError::Relative { life })).ok();
      return;
    }
    if birth.cwd.is_empty() {
      let parent = || record.parent().map_or_else(String::new, |one| one.display().to_string());
      birth.cwd = records::checkout(record).unwrap_or_else(parent);
    }
    let holder = birth.holder.clone();
    let opened = match self.held.get_mut(&life).map(|held| &mut held.stage) {
      Some(Stage::Living(_)) => self.answers(&life, birth.answerer.as_ref()),
      Some(Stage::Ending(waiting)) => return waiting.push((birth, reply)),
      None => self.opened(&life, birth),
    };
    reply.send(opened.and_then(|()| self.held_by(&life, holder))).ok();
  }

  /// A later open with `answers` of a life that lives: its peer answers the models of the life in
  /// the place of a peer that is gone, and is refused while that one lives. The models of a life
  /// that no peer answers stay its models.
  fn answers(&self, life: &str, asked: Option<&Answerer>) -> Result<(), ProtocolError> {
    let held = self.held.get(life).and_then(|held| held.answerer.as_ref());
    match (asked, held) {
      (Some(asked), Some(held)) => held.taken_by(&asked.outbox()),
      _ => Ok(()),
    }
  }

  /// The life attached by the peer that opened it, when that peer asked to, before any end of
  /// the life can pass: a life with no holder ends after the grace, which may be none.
  fn held_by(&mut self, life: &str, holder: Option<Holder>) -> Result<Answer, ProtocolError> {
    match holder {
      Some(Holder { peer, outbox, from }) => self.attach(life, from, peer, &outbox),
      None => Ok(Answer::Done),
    }
  }

  /// The operators who are members of each life, whom a model asks as `operator/<login>`: the
  /// user of the daemon, then each operator of the access list of the tailnet, each once.
  fn operators(&self) -> Vec<String> {
    let mut all = vec![self.user.clone()];
    let listed = self.settings.roles().into_iter().flat_map(Roles::operators);
    for operator in listed {
      if !all.contains(&operator) {
        all.push(operator);
      }
    }
    all
  }

  /// The opening whose catalog lists the models that an open with these settings may take: those
  /// of the daemon where the peer names none.
  fn offering(
    &self,
    cwd: Option<String>,
    config: Option<String>,
    claude: Option<String>,
  ) -> Opening {
    let base = &self.settings.opening;
    Opening {
      directory: cwd.unwrap_or_default(),
      config: config.or_else(|| base.config.clone()),
      claude: claude.or_else(|| base.claude.clone()),
      ..base.clone()
    }
  }

  /// A life born on a thread of its own, with no holder yet, and watched for its end.
  fn opened(&mut self, life: &str, birth: Birth) -> Result<(), ProtocolError> {
    let Birth { cwd, actor, roster, skills, config, claude, answerer, holder: _ } = birth;
    let base = &self.settings.opening;
    let config = config.or_else(|| base.config.clone());
    let answer = answerer.as_ref().map(|one| Answered(one.hosted()));
    let opening = Opening {
      record: Some(life.to_owned()),
      directory: cwd.clone(),
      actor: actor.or_else(|| base.actor.clone()),
      // Each life takes a home of its own, so a change of its roster changes no other life.
      roster: roster.or_else(|| base.roster.as_ref().and_then(Roster::get)).map(Roster::from),
      skills: skills.or(base.skills),
      config: config.clone(),
      claude: claude.or_else(|| base.claude.clone()),
      answer: answer.or_else(|| base.answer.clone()),
      members: Some(self.members.clone()),
      ..base.clone()
    };
    let handle = Life::spawn(opening)?;
    self.faults.remove(life);
    self.born += 1;
    let watch = Watch {
      life: handle.clone(),
      record: life.to_owned(),
      born: self.born,
      stall: self.settings.stall,
      log: self.settings.opening.log.clone(),
    };
    tokio::spawn(watch.watched(self.asks.clone()));
    tokio::spawn(kits::served(handle.clone(), life.to_owned(), Inside(self.asks.clone())));
    let (mut told, asks, record) = (handle.cards(), self.asks.clone(), life.to_owned());
    tokio::spawn(async move {
      while told.changed().await.is_ok()
        && let Some(asks) = asks.upgrade()
      {
        asks.send(Asked::Carded { life: record.clone() }).ok();
      }
    });
    let stage = Stage::Living(Holders::new(self.settings.grace));
    self
      .held
      .insert(life.to_owned(), Held { handle, cwd, config, born: self.born, stage, answerer });
    // The life changes its record, so the index that the daemon made of it is asked again later.
    self.indexing.remove(life);
    self.carded(life);
    Ok(())
  }

  /// The peer that answers the models of a life, or the refusal that none does.
  fn answerer(&self, life: &str) -> Result<&Answerer, ProtocolError> {
    match self.held.get(life) {
      Some(Held { answerer: Some(one), .. }) => Ok(one),
      Some(_) => Err(ProtocolError::Answerless { life: life.to_owned() }),
      None => Err(ProtocolError::Closed { life: life.to_owned() }),
    }
  }

  /// The lives that a daemon before this one gave, opened again, each with its pins.
  fn adopt(&mut self, handed: Vec<Handed>) {
    for Handed { life, cwd, pins } in handed {
      if let Err(no) = self.opened(&life, Birth { cwd, ..Birth::default() }) {
        report(self.settings.opening.log.as_ref(), &format_args!("{life} did not open: {no}"));
      } else if let Ok((_, holders)) = living(&mut self.held, &life) {
        for pin in pins {
          holders.pin(pin);
        }
      }
    }
  }

  /// A peer attached to a life, which hears each event of the life from a place in its log. A
  /// window holds the life, and a skill, under its name, serves views of it and holds nothing.
  #[expect(
    clippy::too_many_arguments,
    reason = "an attach takes the life, the place in its log, the peer, and the outbox that the events go to"
  )]
  fn attach(
    &mut self,
    life: &str,
    from: Seq,
    peer: Peer,
    outbox: &Outbox,
  ) -> Result<Answer, ProtocolError> {
    let skill = match peer.kind {
      Kind::Skill => Some(peer.name.clone().ok_or(ProtocolError::Nameless)?),
      Kind::Window | Kind::Daemon => None,
    };
    let Ok((handle, holders)) = living(&mut self.held, life) else {
      // A life that a fault ended before the peer attached it tells its events and its end all the
      // same, so the peer learns why, or the refusal says why once a window let it go.
      let faulted =
        self.faults.get(life).ok_or_else(|| ProtocolError::Closed { life: life.to_owned() })?;
      let handle =
        faulted.life.as_ref().ok_or_else(|| ProtocolError::Refused { why: faulted.why.clone() })?;
      let teller = Teller { life: life.to_owned(), opens: None, outbox: outbox.clone() };
      tokio::spawn(teller.told(handle.events(from), self.asks.clone()));
      return Ok(Answer::Done);
    };
    let opens = skill.is_none().then(|| handle.opens());
    let teller = Teller { life: life.to_owned(), opens, outbox: outbox.clone() };
    let told = tokio::spawn(teller.told(handle.events(from), self.asks.clone())).abort_handle();
    if let Some(name) = skill {
      self.views.attach(Skill { life: life.to_owned(), name, outbox: outbox.clone(), told });
      self.served(life);
    } else {
      holders.attach(Window { peer, outbox: outbox.clone(), told, writes: None });
      holders.present(life);
      let skills = self.views.served(life);
      outbox.send(Frame::Served { life: life.to_owned(), skills }).ok();
      self.carded(life);
    }
    Ok(Answer::Done)
  }

  /// A peer that let go of a life: a window of its hold and of its views, and a skill of its views.
  fn detach(&mut self, life: &str, outbox: &Outbox) -> Result<Answer, ProtocolError> {
    if let Some(Faulted { life: shown @ Some(_), .. }) = self.faults.get_mut(life) {
      *shown = None;
      return Ok(Answer::Done);
    }
    let (_, holders) = living(&mut self.held, life)?;
    let was = holders.detach(outbox);
    if was {
      holders.present(life);
      self.carded(life);
    }
    let skill = self.views.left(life, outbox);
    if skill {
      self.served(life);
    }
    (was || skill)
      .then_some(Answer::Done)
      .ok_or_else(|| ProtocolError::Unattached { life: life.to_owned() })
  }

  /// The skills attached to a life told to each of its windows, after a skill attached or left.
  fn served(&mut self, life: &str) {
    let skills = self.views.served(life);
    if let Ok((_, holders)) = living(&mut self.held, life) {
      holders.tell(&Frame::Served { life: life.to_owned(), skills });
    }
  }

  /// A pin that holds a life, which its cards say.
  fn pin(&mut self, life: &str, holder: String) -> Result<Answer, ProtocolError> {
    let pinned = living(&mut self.held, life).map(|(_, holders)| holders.pin(holder));
    self.carded(life);
    pinned.map(|()| Answer::Done)
  }

  /// A pin let go, which its cards say, or its refusal when no pin of that holder holds the life.
  fn unpin(&mut self, life: &str, holder: String) -> Result<Answer, ProtocolError> {
    let unpinned = living(&mut self.held, life).map(|(_, holders)| holders.unpin(&holder));
    self.carded(life);
    let gone = || ProtocolError::Unpinned { life: life.to_owned(), holder };
    unpinned.and_then(|held| held.then_some(Answer::Done).ok_or_else(gone))
  }

  /// The draft that the person of a window writes, told to each window of the life.
  fn writes(
    &mut self,
    life: &str,
    draft: Option<Draft>,
    outbox: &Outbox,
  ) -> Result<Answer, ProtocolError> {
    let (_, holders) = living(&mut self.held, life)?;
    if !holders.writes(outbox, draft) {
      return Err(ProtocolError::Unattached { life: life.to_owned() });
    }
    holders.present(life);
    Ok(Answer::Done)
  }

  /// A life that a peer ends now, with its image, whatever pins hold it, unless a window of
  /// another peer shows it, after the halt of its open work that a kill asks. Its windows hear its
  /// end as at the end of its grace.
  fn end(
    &mut self,
    life: &str,
    halt: Option<Command>,
    outbox: &Outbox,
  ) -> Result<Answer, ProtocolError> {
    let closed = || ProtocolError::Closed { life: life.to_owned() };
    let held = self.held.get_mut(life).ok_or_else(closed)?;
    match &held.stage {
      Stage::Living(holders) if holders.elsewhere(outbox) => {
        Err(ProtocolError::Shown { life: life.to_owned() })
      }
      Stage::Living(_) => {
        held.stage = Stage::Ending(Vec::new());
        let handle = held.handle.clone();
        tokio::spawn(async move {
          // A halt that the life refuses leaves its work for the next life, which a pause keeps.
          if let Some(halt) = halt {
            handle.send(halt).await.ok();
          }
          end(&handle).await;
        });
        self.carded(life);
        Ok(Answer::Done)
      }
      Stage::Ending(_) => Err(closed()),
    }
  }

  /// The delete of the session of a record, as [`Verb::Delete`] says: its life ends first when one
  /// lives, then its files move to the trash on a thread that may block, and the cards of the
  /// record go.
  fn delete(&mut self, life: String, outbox: &Outbox, reply: Replied) {
    let ending = match self.held.get_mut(&life) {
      Some(Held { stage: Stage::Living(holders), .. }) if holders.elsewhere(outbox) => {
        reply.send(Err(ProtocolError::Shown { life })).ok();
        return;
      }
      Some(held) => {
        held.stage = Stage::Ending(Vec::new());
        Some(held.handle.clone())
      }
      None => None,
    };
    let asks = self.asks.clone();
    tokio::spawn(async move {
      if let Some(handle) = ending {
        end(&handle).await;
      }
      let record = PathBuf::from(&life);
      let moved = spawn_blocking(move || trash::trashed(&record)).await;
      let answer = match moved {
        Ok(Ok(folder)) => Ok(Answer::Value(Value::String(folder.display().to_string()))),
        Ok(Err(no)) => Err(ProtocolError::Refused { why: no.to_string() }),
        Err(no) => Err(ProtocolError::Refused { why: no.to_string() }),
      };
      if let Some(asks) = asks.upgrade() {
        asks.send(Asked::Carded { life }).ok();
      }
      reply.send(answer).ok();
    });
  }

  /// A view that a window mounts in a slot of a life that it holds.
  fn mount(&mut self, mount: Mount, peer: &Peer, outbox: &Outbox) -> Result<Answer, ProtocolError> {
    let (_, holders) = living(&mut self.held, &mount.life)?;
    if !holders.holds(outbox) {
      return Err(ProtocolError::Unattached { life: mount.life });
    }
    self.views.mount(mount, peer, outbox).map(|()| Answer::Done)
  }

  /// The data folder of furb of the daemon.
  fn data(&self) -> PathBuf {
    self.settings.data.clone().unwrap_or_else(records::data)
  }

  /// The projects of the records that [`Self::listed`] gives, then the folder of the sessions with
  /// no project, with the count of those sessions and the second of the last write of one.
  fn projects(&self, config: Option<String>) -> Vec<Project> {
    let folder = records::detached(&self.data());
    let listed = self.listed(config);
    let alone: Vec<&Listed> =
      listed.iter().filter(|one| Path::new(&one.life).starts_with(&folder)).collect();
    let mut projects = Project::of(&listed);
    projects.push(Project {
      folder: folder.display().to_string(),
      sessions: alone.len(),
      used: alone.iter().filter_map(|one| one.used).max(),
      detached: true,
    });
    projects
  }

  /// Each record of the workspaces of the list in a config folder, the config folder of the
  /// daemon when none is given, and each life of the daemon, by the path of its record, with
  /// whether a life holds it, whether that life lives or ends, whether a window holds it, and the
  /// name of its session.
  fn listed(&self, config: Option<String>) -> Vec<Listed> {
    let config = config.or_else(|| self.settings.opening.config.clone());
    let folder = config.map_or_else(|| Places::here().config, PathBuf::from);
    let found = records::recorded(&folder, &self.data());
    let mut listed: Vec<Listed> = Vec::new();
    for one in &found {
      for life in &one.records {
        let (project, used) = (one.project.clone(), used(life));
        let (held, open, watched, pins, name) = (false, false, false, Vec::new(), None);
        let life = life.clone();
        listed.push(Listed { life, project, used, held, open, watched, pins, name });
      }
    }
    for (life, held) in &self.held {
      let (open, name) = (matches!(held.stage, Stage::Living(_)), held.handle.name());
      let (watched, pins) = match &held.stage {
        Stage::Living(holders) => (!holders.presence().is_empty(), holders.pins()),
        Stage::Ending(_) => (false, Vec::new()),
      };
      if let Some(one) = listed.iter_mut().find(|one| &one.life == life) {
        (one.held, one.open, one.watched, one.pins, one.name) = (true, open, watched, pins, name);
        continue;
      }
      // A record that a life opens stands in the list before the disk holds it, and a session with
      // no project stands in none.
      let at = Path::new(life).parent();
      let alone = Path::new(life).starts_with(records::detached(&self.data()));
      let project = match found.iter().find(|one| Some(one.folder.as_path()) == at) {
        Some(one) => one.project.clone(),
        None => records::checkout(Path::new(life)).filter(|_| !alone),
      };
      let (held, used) = (true, used(life));
      listed.push(Listed { life: life.clone(), project, used, held, open, watched, pins, name });
    }
    listed.sort_by(|one, other| one.life.cmp(&other.life));
    listed
  }

  /// The cards of the machine for a peer that asks them, which hears each change from now on:
  /// the cards of each record of the list of the daemon. A peer that heard them before hears what
  /// changed since.
  fn cards(&mut self, peer: &Outbox) -> Vec<Card> {
    self.told.watched();
    let mut all = Vec::new();
    for Listed { life, project, .. } in self.listed(None) {
      let cards = self.cards_of(&life, project.as_ref());
      all.extend(cards.iter().cloned());
      self.told.tell(&life, project, cards);
    }
    self.told.watch(peer.clone());
    all
  }

  /// The cards of one record told again to each peer that hears the cards, when they changed.
  fn carded(&mut self, life: &str) {
    if !self.told.watched() {
      return;
    }
    let project = match self.told.project(life) {
      Some(project) => project.clone(),
      None => {
        self.listed(None).into_iter().find(|one| one.life == life).and_then(|one| one.project)
      }
    };
    let cards = self.cards_of(life, project.as_ref());
    self.told.tell(life, project, cards);
  }

  /// The cards of one record of a project now: those that its life told, when one lives and
  /// told some, else those of the index beside it, which may name an older tip of the record. A
  /// record that no life holds and whose index does not name its tip goes once to the task that
  /// makes its index again, and a record with no index gives no card until that task ends. So no
  /// list waits for the fold of a record, and no card comes that then goes.
  fn cards_of(&mut self, life: &str, project: Option<&String>) -> Vec<Card> {
    let record = Path::new(life);
    let (viewers, pins) = match self.held.get(life) {
      Some(Held { stage: Stage::Living(holders), .. }) => {
        let viewers = holders.presence().into_iter().map(|one| one.operator).collect();
        (viewers, holders.pins())
      }
      _ => (Vec::new(), Vec::new()),
    };
    let held = self.held.contains_key(life);
    let card = |session: &Session, since, thread| Card {
      life: life.to_owned(),
      session: session.name.clone(),
      project: project.cloned(),
      refused: session.refused.clone(),
      held,
      viewers: viewers.clone(),
      pins: pins.clone(),
      since,
      thread,
    };
    let told = self.session(life);
    let stale = told.as_ref().is_none_or(|(_, fresh)| !fresh);
    if !held && stale && record.is_file() && self.indexing.insert(life.to_owned()) {
      // The task ends with the daemon, and then no peer hears a card.
      self.index.send(life.to_owned()).ok();
    }
    let Some((session, _)) = told else { return Vec::new() };
    let stands = |thread: view::Card| if held { thread } else { thread.at_rest() };
    let threads = session.threads.iter().cloned();
    threads.map(|one| card(&session, one.since, stands(one.thread))).collect()
  }

  /// The session of a record now, and whether it stands at the tip of the record: the one that
  /// its life told, when the daemon holds one that told one, else the one of the index beside it.
  /// A life that opens tells no session until its fold stands, and its open can write to its
  /// record first, so its index says its threads until then.
  fn session(&self, life: &str) -> Option<(Arc<Session>, bool)> {
    match self.held.get(life).and_then(|one| one.handle.session()) {
      Some(told) => Some((told, true)),
      None => cards::kept(Path::new(life)).map(|(kept, fresh)| (Arc::new(kept), fresh)),
    }
  }

  /// What a site sent in the project of a record, the newest first and each text once: what it
  /// sent to that record, then to each other record of the project, as [`Self::project`] orders
  /// them. What the life of the record holds now comes before what its cards told.
  fn history(&self, life: &str, site: &str, held: Vec<Sent>) -> Vec<Sent> {
    let mut seen = HashSet::new();
    let mut history: Vec<Sent> = Vec::new();
    let held = held.into_iter().rev().filter(|one| one.by == site);
    history.extend(held.filter(|one| seen.insert(one.text.clone())));
    for record in self.project(life) {
      let Some((session, _)) = self.session(&record) else { continue };
      let his = session.sent.iter().rev().filter(|one| one.by == site);
      history.extend(his.filter(|one| seen.insert(one.text.clone())).cloned());
    }
    history
  }

  /// The skills of the first record of the project of a record, as [`Self::project`] orders them,
  /// whose life read them, so a new session of a project offers the skills of its last one.
  fn skills(&self, life: &str) -> Vec<view::Skill> {
    let read = |record: String| self.session(&record).map(|(one, _)| one.skills.clone());
    self.project(life).into_iter().filter_map(read).find(|one| !one.is_empty()).unwrap_or_default()
  }

  /// A record, then each other record of its project, the record that changed last first.
  fn project(&self, life: &str) -> Vec<String> {
    let listed = self.listed(None);
    let project = |one: &str| {
      let listed = listed.iter().find(|listed| listed.life == one);
      listed.and_then(|one| one.project.clone()).or_else(|| records::checkout(Path::new(one)))
    };
    let ours = project(life);
    let mut others: Vec<(u64, &str)> = listed
      .iter()
      .filter(|one| one.life != life && ours.is_some() && one.project == ours)
      .map(|one| (cards::changed(Path::new(&one.life)), one.life.as_str()))
      .collect();
    others.sort_by_key(|one| Reverse(one.0));
    [life].into_iter().chain(others.into_iter().map(|one| one.1)).map(str::to_owned).collect()
  }

  /// When the first life with no holder ends.
  fn due(&self) -> Option<Instant> {
    let idle = self.held.values().filter_map(|held| match &held.stage {
      Stage::Living(holders) => holders.idle(),
      Stage::Ending(_) => None,
    });
    idle.min()
  }

  /// Each life whose grace passed, told to write its image and end.
  fn expire(&mut self) {
    let now = Instant::now();
    for held in self.held.values_mut() {
      if let Stage::Living(holders) = &held.stage
        && holders.idle().is_some_and(|at| at <= now)
      {
        held.stage = Stage::Ending(Vec::new());
        let handle = held.handle.clone();
        tokio::spawn(async move { end(&handle).await });
      }
    }
  }

  /// A life that ended, in the birth that the daemon holds: gone, with the fault that ended it,
  /// and opened again for each open that waited for its end.
  fn ended(&mut self, life: &str, born: u64, fault: Option<String>) {
    if self.held.get(life).is_none_or(|held| held.born != born) {
      return;
    }
    self.views.ended(life);
    let gone = self.held.remove(life);
    if let Some(why) = fault {
      let life_of = gone.as_ref().map(|held| held.handle.clone());
      self.faults.insert(life.to_owned(), Faulted { why, life: life_of });
    }
    self.carded(life);
    let Some(Held { stage: Stage::Ending(waiting), .. }) = gone else { return };
    let Some((first, _)) = waiting.first() else { return };
    let opened = self.opened(life, first.clone());
    for (birth, one) in waiting {
      one.send(opened.clone().and_then(|()| self.held_by(life, birth.holder))).ok();
    }
  }

  /// The handover asked, once each command that a life ran at the ask ended: the end of a life cuts
  /// its commands, which no later life takes again. A command that starts after the ask ends at the
  /// handover as interrupted, as a life that opens from its image closes one, so its model reads
  /// that end and runs it again, and a busy life never holds the handover for ever. A program that
  /// a life asked, by the act upgrade, names that life, and the handover waits for no command of
  /// it, since that life made the build. Each life then writes its image while it goes on, so its
  /// end writes none and no life of the record is silent for that write. For a build of another
  /// Monty each life crosses to it in place of that image, as [`Command::Leave`] says. The daemon
  /// serves each peer meanwhile, and its log names each life that it waits for.
  fn settle(&self, from: Option<&str>, round: u64, monty: Option<String>) {
    let living = self.held.iter().filter(|(_, held)| matches!(held.stage, Stage::Living(_)));
    let lives: Vec<(String, LifeHandle, BTreeSet<Name>)> = living
      .map(|(life, held)| {
        let builds = from == Some(life.as_str());
        let commands = if builds { BTreeSet::new() } else { held.handle.commands() };
        (life.clone(), held.handle.clone(), commands)
      })
      .collect();
    let (log, asks) = (self.settings.opening.log.clone(), self.asks.clone());
    let still = self.settings.stall;
    tokio::spawn(async move {
      let runs = lives.iter().filter(|(_, _, commands)| !commands.is_empty());
      waits(log.as_ref(), "each command of", runs.clone().map(|(record, ..)| record.as_str()));
      let settled = runs.map(|(record, life, commands)| async {
        tokio::select! {
          () = life.settled(commands) => {}
          () = life.still(still) => stood(log.as_ref(), record, still),
        }
      });
      future::join_all(settled).await;
      let records = lives.iter().map(|(record, ..)| record.as_str());
      let (what, last) = match monty {
        Some(monty) => ("the crossing to another Monty of each life", Command::Leave { monty }),
        None => ("the image of each life", Command::Keep),
      };
      waits(log.as_ref(), what, records);
      // A life that ended, or whose thread stands still, does neither, and the handover then ends
      // it as it can.
      let kept = lives.iter().map(|(_, life, _)| async {
        tokio::select! {
          _ = life.send(last.clone()) => {}
          () = life.still(still) => {}
        }
      });
      future::join_all(kept).await;
      if let Some(asks) = asks.upgrade() {
        asks.send(Asked::Settled(round)).ok();
      }
    });
  }

  /// The handover: each window detached, each life told to end, then each life that lives, with
  /// its pins, given to the peer that asked once the listener stopped. A life that ends already
  /// ends here and goes to no one: the open that waited for it is refused, and the next open opens
  /// it from its record.
  fn handover(self, Settling { asker, reply, monty, .. }: Settling) {
    let (mut handed, mut lives) = (Vec::new(), Vec::new());
    for (life, held) in self.held {
      match held.stage {
        Stage::Living(holders) => {
          handed.push(Handed { life: life.clone(), cwd: held.cwd, pins: holders.release() });
        }
        Stage::Ending(waiting) => {
          for (_, one) in waiting {
            one.send(Err(ProtocolError::Stopped)).ok();
          }
        }
      }
      lives.push((life, held.handle));
    }
    let ends = Ends { log: self.settings.opening.log.clone(), still: self.settings.stall, monty };
    tokio::spawn(gave(lives, ends, self.leave, Leaving { handed, asker, reply }));
  }
}

impl Lives {
  /// The stop that the system asked: each open that waits is refused, and each life ends with its
  /// image, then the reply. The daemon ends then, so the task holds no life after it.
  fn stop(&mut self, reply: oneshot::Sender<()>) {
    let mut lives = Vec::new();
    for held in mem::take(&mut self.held).into_values() {
      if let Stage::Ending(waiting) = held.stage {
        for (_, one) in waiting {
          one.send(Err(ProtocolError::Stopped)).ok();
        }
      }
      lives.push(held.handle);
    }
    tokio::spawn(async move {
      future::join_all(lives.iter().map(end)).await;
      reply.send(()).ok();
    });
  }
}

/// The asks of the system to stop the daemon, or none when the system gives none, which the log
/// says.
fn heard(log: Option<&Log>) -> Option<Stops> {
  let heard = Stops::heard();
  heard.inspect_err(|no| report(log, &format_args!("no ask of the system stops it: {no}"))).ok()
}

/// The daemon stopped as the system asked: each life ends with its image, unless a second ask
/// comes first, which ends the daemon at once.
async fn stop(
  daemon: &Daemon,
  stops: Option<&mut Stops>,
  log: Option<&Log>,
) -> Result<(), DaemonError> {
  tokio::select! {
    () = daemon.stop() => {}
    () = stopped(stops) => report(log, &"a second ask stops it at once"),
  }
  Ok(())
}

/// The asks to stop that the daemon heard, or none when it hears none.
async fn stopped(stops: Option<&mut Stops>) {
  match stops {
    Some(stops) => stops.next().await,
    None => future::pending().await,
  }
}

/// The handle and the holders of a life that lives, or the refusal that none lives on its record.
fn living<'a>(
  held: &'a mut HashMap<String, Held>,
  life: &str,
) -> Result<(&'a LifeHandle, &'a mut Holders), ProtocolError> {
  match held.get_mut(life) {
    Some(Held { handle, stage: Stage::Living(holders), .. }) => Ok((handle, holders)),
    _ => Err(ProtocolError::Closed { life: life.to_owned() }),
  }
}

/// The report of what the handover waits for, with the record of each life of it, when it waits for
/// one.
fn waits<'a>(log: Option<&Log>, what: &str, records: impl Iterator<Item = &'a str>) {
  let records: Vec<&str> = records.collect();
  if !records.is_empty() {
    report(log, &format_args!("the handover waits for {what}: {}", records.join(", ")));
  }
}

/// The report of a life whose thread stood still for the bound of a stall while the handover
/// waited for it, which goes on without it: the end of this process takes that thread with it.
fn stood(log: Option<&Log>, record: &str, still: Duration) {
  let seconds = still.as_secs();
  report(
    log,
    &format_args!(
      "the thread of the life of {record} stood still for {seconds} s, so the handover goes on without it"
    ),
  );
}

/// The moment when a life with no holder ends, or never.
async fn until(due: Option<Instant>) {
  match due {
    Some(at) => sleep_until(at).await,
    None => future::pending().await,
  }
}

/// A life told to end, with its image, once its commands before ran, and the reply once it ended.
/// A life whose record does not hold each fact that it said yet, as on a full disk, keeps the end
/// and ends once the record holds them, so the daemon tells it once. A fault of that end is the
/// fault of the event `Ended` of the life, which its windows and its watch hear, so the reply tells
/// only the moment of the end.
async fn end(life: &LifeHandle) {
  life.send(Command::End).await.ok();
}

/// The watch of one birth of a life, which no word of the life runs: its handle, its record, its
/// birth, the bound of a stall, and the log of the reports of the daemon.
struct Watch {
  life: LifeHandle,
  record: String,
  born: u64,
  stall: Duration,
  log: Option<Log>,
}

impl Watch {
  /// The life watched until its end, which the daemon hears. Each stall goes to the daemon, which
  /// tells each window, and as a message of None to the chain that stalled, or to the root chain
  /// for a stall of the life, so the actor of that chain wakes.
  /// A life whose thread hangs takes the message late or never, and the watch goes on.
  /// The watch tells no stall while the life opens or crosses, since the life then still tells acts
  /// that its next birth does not hold.
  async fn watched(self, asks: mpsc::WeakUnboundedSender<Asked>) {
    // The watch holds the acts that live, which the log keeps, and reads no fact of the past.
    let mut events = pin!(self.life.held(0));
    let mut quiet = Quiet::new(self.stall);
    let mut opens = self.life.opens();
    let mut end = None;
    'watch: loop {
      tokio::select! {
        biased;
        next = events.next() => {
          // Each event that is ready now is heard before the watch looks when its next stall
          // comes, since a look reads each act that lives and a birth tells thousands of events.
          let mut next = next;
          loop {
            let Some((_, event)) = next else { break 'watch };
            if let Event::Ended(fault) = &*event {
              end = Some(fault.clone());
            }
            quiet.heard(&event);
            match events.next().now_or_never() {
              Some(ready) => next = ready,
              None => break,
            }
          }
        }
        () = opens.stands() => quiet.stood(Instant::now()),
        () = until(quiet.due()), if opens.ended() => {
          // A crossing can begin while the watch waits for the stall.
          if !opens.ended() {
            continue;
          }
          for Stall { acts, notice, chain } in quiet.stalled(Instant::now()) {
            let (life, born) = (self.record.clone(), self.born);
            if let Some(asks) = asks.upgrade() {
              asks.send(Asked::Stalled { life, born, acts, notice: notice.clone() }).ok();
            }
            let (handle, record, log) = (self.life.clone(), self.record.clone(), self.log.clone());
            tokio::spawn(woken(handle, record, notice, chain, log));
          }
        }
      }
    }
    let why = match &end {
      Some(Some(fault)) => fault,
      Some(None) => "with no fault",
      None => "with no event of its end",
    };
    report(self.log.as_ref(), &format_args!("the life of {} ended: {why}", self.record));
    if let Some(asks) = asks.upgrade() {
      asks.send(Asked::Ended { life: self.record, born: self.born, fault: end.flatten() }).ok();
    }
  }
}

/// The message of a stall sent to a chain of a life, or to its root with no chain, as a prompt of
/// None, or the report of why the life refused it.
#[expect(
  clippy::too_many_arguments,
  reason = "a wake takes the life, its record and the notice that it says, the chain that it goes to, and the log that tells a refusal"
)]
async fn woken(
  life: LifeHandle,
  record: String,
  notice: String,
  on: Option<String>,
  log: Option<Log>,
) {
  let to = on.clone().unwrap_or_else(|| "its root".to_owned());
  // The watch speaks for itself, so the threads of the operator read the notice as none of his.
  let message = Command::Prompt { shape: "None".to_owned(), message: notice, to: None, on }
    .by(WATCH.to_owned());
  if let Err(no) = life.send(message).await {
    report(log.as_ref(), &format_args!("{record} stalled, and {to} took no message: {no}"));
  }
}

/// What the daemon pushes of a life to a peer that attached it: its events, and, to a window, how
/// far its open stands.
struct Teller {
  life: String,
  opens: Option<Heard>,
  outbox: Outbox,
}

impl Teller {
  /// The events of the life pushed to the peer, no more than [`WAITING`] of them ahead of what the
  /// peer read, until the life ends or the peer is gone, which the daemon hears. The frames of an
  /// open go when [`Heard`] says that they are due, and the last of them before the next event, so
  /// the frame that ends an open comes before the first event that the open told.
  async fn told(
    self,
    events: impl Stream<Item = (Seq, Arc<Event>)>,
    asks: mpsc::WeakUnboundedSender<Asked>,
  ) {
    let Self { life, mut opens, outbox } = self;
    // Each frame of an event names the life by this one text, which it shares.
    let named = Name::from(life.as_str());
    let mut events = pin!(events);
    loop {
      let event = tokio::select! {
        biased;
        () = outbox.closed() => break,
        () = due(opens.as_mut()) => None,
        next = events.next() => match next {
          Some(event) => Some(event),
          None => return,
        },
      };
      if event.is_some() {
        outbox.room(WAITING).await;
      }
      let paced = event.is_none();
      let due = |opens: &&mut Heard| paced || opens.ended();
      let opening = opens.iter_mut().filter(due).flat_map(|opens| opens.frames(&life));
      let event = event.map(|(seq, event)| Frame::Event { life: Arc::clone(&named), seq, event });
      if opening.chain(event).any(|frame| outbox.send(frame).is_err()) {
        break;
      }
    }
    if let Some(asks) = asks.upgrade() {
      asks.send(Asked::Left { life, outbox }).ok();
    }
  }
}

/// Once a window has a frame of an open to hear, and never for a peer that hears none.
async fn due(opens: Option<&mut Heard>) {
  match opens {
    Some(opens) => opens.due().await,
    None => future::pending().await,
  }
}

/// How the lives of a handover end: the log that says which ones it waits for, how long a thread
/// may stand still, and the Monty of the next build when it is another one.
struct Ends {
  log: Option<Log>,
  still: Duration,
  monty: Option<String>,
}

/// The handover once each life ended, however long that takes, given to
/// the listener, or refused when the listener is gone. The log says which lives it waits for.
async fn gave(
  lives: Vec<(String, LifeHandle)>,
  Ends { log, still, monty }: Ends,
  leave: oneshot::Sender<Leaving>,
  mut leaving: Leaving,
) {
  waits(log.as_ref(), "each life to end", lives.iter().map(|(record, _)| record.as_str()));
  let ended = lives.iter().map(|(record, life)| async {
    let ends = async {
      // A life that opened since the others crossed crosses now, and one that crossed replies at
      // once.
      if let Some(monty) = monty.clone() {
        life.send(Command::Leave { monty }).await.ok();
      }
      end(life).await;
    };
    tokio::select! {
      () = ends => None,
      () = life.still(still) => Some(record.clone()),
    }
  });
  let stuck: Vec<String> = future::join_all(ended).await.into_iter().flatten().collect();
  for record in &stuck {
    stood(log.as_ref(), record, still);
  }
  // A life whose thread stands still holds its record until this process ends, so the next
  // daemon opens it by its record when a window asks for it, and not at once.
  leaving.handed.retain(|one| !stuck.contains(&one.life));
  if let Err(Leaving { reply, .. }) = leave.send(leaving) {
    reply.send(Err(ProtocolError::Stopped)).ok();
  }
}
