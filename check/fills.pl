# fills.pl FILE: takes all the room of a disk as one file. On a Mac with no write: 500 MB of them took from 1 to 193 s there, and held up each play beside it.
open F, ">", shift or die $!;
if ($^O ne "darwin") { 1 while syswrite F, "\0" x 1048576 }
else { for $n (reverse 12 .. 28) { 1 while fcntl F, 42, $_ = pack "Iiqqq", 4, 3, 0, 1 << $n, 0 } }  # F_PREALLOCATE, all of it, from the end of what it has
