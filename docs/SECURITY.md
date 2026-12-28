# Security

Please report a vulnerability [privately on GitHub](https://github.com/uael/furb/security/advisories/new) and not in an issue. Say which version you have (`furb --version`), what you did and what happened. Fixes go into the next release, and older releases don't get them.

furb runs the commands of a model as your user and doesn't ask first, so a model that runs a harmful command isn't a vulnerability in furb. The [README](../README.md) says how to limit what it can reach.

These are vulnerabilities:

- somebody you didn't invite can read or steer one of your sessions
- a guest can do more than you allowed
- a kit gets installed, or changes, without your yes
- an API key shows up in a session, in its log or in an error
