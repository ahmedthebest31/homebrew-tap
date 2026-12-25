cask "naqlink" do
  version "1.0.1"

  on_arm do
    url "https://github.com/ahmedthebest31/naqlink/releases/download/v#{version}/naqlink-mac-apple-silicon.zip"
    sha256 "75a6dfbb46b7188dc5c06371645fc831e3e103d120b30d2d7001cb30cc49df39"
  end

  on_intel do
    url "https://github.com/ahmedthebest31/naqlink/releases/download/v#{version}/naqlink-mac-intel.zip"
    sha256 "220746b3b28a147ac570d74bac51df49297f77ece5c62a61540a95b6095826b6"
  end

  name "naqlink"
  desc "Shares files between devices on your own network through a browser"
  homepage "https://github.com/ahmedthebest31/naqlink"

  livecheck do
    url "https://github.com/ahmedthebest31/naqlink/releases/latest"
    strategy :github_latest
  end

  depends_on macos: ">= :monterey"

  app "naqlink.app"

  caveats do
    <<~EOS
      naqlink is not signed by Apple, so the first time you open it macOS says it
      cannot check the app for malicious software and offers to move it to the
      Trash. That warning is about the missing signature, not about naqlink.

      To get past it: try to open the app once, then open System Settings, go to
      Privacy & Security, scroll down to the Security section and click
      "Open Anyway" next to naqlink. macOS remembers the choice after that.

      You can also clear the flag yourself before the first launch:

        xattr -dr com.apple.quarantine "#{appdir}/naqlink.app"
    EOS
  end
end
