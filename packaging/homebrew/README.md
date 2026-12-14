# Homebrew (macOS and Linux)

`Formula/romarr.rb` builds ROMarrNG from source into a private Python virtualenv. The formula is prepared for a ROMarrNG-owned tap, but no tap publication is claimed until the repository is created and configured.

When published, install instructions will use the ROMarrNG tap; do not use the upstream `blizzhacker/romarr` tap for this fork. Release automation updates source URLs and checksums from ROMarrNG release artifacts.

The formula keeps the server bound to loopback by default, stores user state in a ROMarrNG-specific directory, and leaves updates to Homebrew rather than enabling the application's self-updater.
