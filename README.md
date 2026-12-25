# Ahmed Samy's Homebrew tap

Formulae and casks for my macOS apps, so they install and update with Homebrew.

## Install

```sh
brew install ahmedthebest31/tap/purelink
brew install --cask ahmedthebest31/tap/cliptype
brew install --cask ahmedthebest31/tap/naqlink
```

## Update

```sh
brew upgrade purelink
brew upgrade --cask cliptype
brew upgrade --cask naqlink
```

## What is in here

| Package | Kind | App |
| --- | --- | --- |
| `purelink` | formula | [PureLink](https://github.com/ahmedthebest31/PureLink), a clipboard cleaner for developers |
| `cliptype` | cask | [ClipType](https://github.com/ahmedthebest31/ClipType), types your clipboard as keystrokes when paste does not work |
| `naqlink` | cask | [naqlink](https://github.com/ahmedthebest31/naqlink), shares files between your own devices through a browser |

## Trust

These packages are not in `homebrew-core` or `homebrew-cask`, so Homebrew treats this tap as third-party and needs explicit trust before it loads anything from it. Installing with the fully qualified name above trusts only that one package, which is all you need.

If you would rather add the tap first, trust the package you want before installing it by short name:

```sh
brew tap ahmedthebest31/tap
brew trust --formula ahmedthebest31/tap/purelink
brew trust --cask ahmedthebest31/tap/cliptype
brew trust --cask ahmedthebest31/tap/naqlink
```

`brew untrust ahmedthebest31/tap` undoes it.

## Signing, and the first time you open the apps

None of these builds are signed with an Apple Developer ID and none of them are notarised by Apple.

`purelink` is a command-line tool. Homebrew does not quarantine formula downloads, so it runs as soon as it is installed.

The two casks are apps, and Homebrew does quarantine cask downloads, so macOS checks them the first time they open. They handle that differently:

**cliptype** clears the quarantine flag as part of the installation, so it opens with no warning. The app is still unsigned, and `brew info --cask cliptype` says so.

**naqlink** leaves the flag alone and tells you what will happen instead. The first time you open it, macOS says it cannot check naqlink for malicious software and offers to move it to the Trash. That message is about the missing signature, not about naqlink. Click Done, then open System Settings, go to Privacy & Security, scroll down to Security and click Open Anyway next to naqlink. macOS remembers the choice after that.

If you would rather deal with it before the first launch, one command does the same thing:

```sh
xattr -dr com.apple.quarantine "/Applications/naqlink.app"
```

## Checksums

`.github/workflows/update.yml` runs once a day. For each package it reads the latest release, downloads every macOS asset, hashes the bytes it actually received, and rewrites the version and the checksums in place. It commits only when something changed, so a quiet day produces no commit.

Nothing here is generated from a number written down somewhere else: the checksum in a file is always the checksum of the file you download.
