cask "cliptype" do
  version "3.0.1"
  sha256 "1b834c94d292757d0617cca6b405fabcedb50740ba24b1d662348be249a01880"

  url "https://github.com/ahmedthebest31/ClipType/releases/download/v#{version}/ClipType-macOS-universal.zip"
  name "ClipType"
  desc "Types your clipboard content as keystrokes when pasting does not work"
  homepage "https://github.com/ahmedthebest31/ClipType"

  livecheck do
    url "https://github.com/ahmedthebest31/ClipType/releases/latest"
    strategy :github_latest
  end

  depends_on macos: ">= :big_sur"

  app "ClipType.app"

  postflight_steps do
    run "/usr/bin/xattr",
        args: ["-dr", "com.apple.quarantine", "{{appdir}}/ClipType.app"],
        must_succeed: false
  end

  caveats do
    <<~EOS
      ClipType is not notarised by Apple, so macOS would normally block it.
      This cask clears the quarantine flag for you. If macOS still refuses to
      open it, run:

        xattr -dr com.apple.quarantine "#{appdir}/ClipType.app"

      and open the app again.
    EOS
  end
end
