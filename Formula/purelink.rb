class Purelink < Formula
  desc "Clipboard cleaner that strips tracking parameters from copied links"
  homepage "https://github.com/ahmedthebest31/PureLink"
  license "GPL-3.0-or-later"

  livecheck do
    url :stable
    strategy :github_latest
  end

  depends_on :macos

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/ahmedthebest31/PureLink/releases/download/v4.1.0/PureLink-v4.1.0-aarch64-apple-darwin"
      sha256 "d8544c7247425d273a349e42eaa9828105430283f55f02a95a1f344d73b856a5"
    else
      url "https://github.com/ahmedthebest31/PureLink/releases/download/v4.1.0/PureLink-v4.1.0-x86_64-apple-darwin"
      sha256 "ed87f0756691d1701f58b099469a0e032e3a279c7391c09df699377bdcfbd5f1"
    end
  end

  def install
    binary = Dir["PureLink-*-apple-darwin"].first
    odie "the macOS binary is missing from the download" if binary.nil?
    bin.install binary => "purelink"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/purelink version")
  end
end
