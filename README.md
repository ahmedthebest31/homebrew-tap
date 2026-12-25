# Ahmed Samy's Homebrew tap

Formulae and casks for my macOS apps, so they install and update with Homebrew.

My Windows builds are on winget, and this tap is the Homebrew side for macOS. Same
idea in both places: install from a terminal, update with one command.

## Install

```sh
brew install ahmedthebest31/tap/purelink
brew install --cask ahmedthebest31/tap/cliptype
```

## Update

```sh
brew upgrade purelink
brew upgrade --cask cliptype
```

## What is in here

| Package | Kind | App |
| --- | --- | --- |
| `purelink` | formula | [PureLink](https://github.com/ahmedthebest31/PureLink), a clipboard cleaner for developers |
| `cliptype` | cask | [ClipType](https://github.com/ahmedthebest31/ClipType), types your clipboard as keystrokes when paste does not work |

## Trust

These packages are not in `homebrew-core` or `homebrew-cask`, so Homebrew treats this tap as third-party and needs explicit trust before it loads anything from it. Installing with the fully qualified name above trusts only that one package, which is all you need.

If you would rather add the tap first, trust the package you want before installing it by short name:

```sh
brew tap ahmedthebest31/tap
brew trust --formula ahmedthebest31/tap/purelink
brew trust --cask ahmedthebest31/tap/cliptype
```

`brew untrust ahmedthebest31/tap` undoes it.

## Signing

The macOS builds are not signed with an Apple Developer ID and are not notarised.

`purelink` is a command-line tool, and Homebrew does not quarantine formula downloads, so it runs as soon as it is installed.

`cliptype` is an app bundle, and Homebrew does quarantine cask downloads. The cask asks Homebrew to clear the quarantine flag after installation, which is what lets macOS open an unnotarised app without the Gatekeeper prompt. If that step is ever refused, the app still installs and `brew info --cask cliptype` prints the one command that fixes it.

## Checksums

`.github/workflows/update.yml` runs once a day. For each package it reads the latest release, downloads the macOS asset, hashes the bytes it actually received, and rewrites the version and the checksum in place. It commits only when something changed, so a quiet day produces no commit.

Nothing here is generated from a number written down somewhere else: the checksum in the file is always the checksum of the file you download.
