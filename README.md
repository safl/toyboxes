<!--
SPDX-FileCopyrightText: Simon A. F. Lund <os@safl.dk>

SPDX-License-Identifier: BSD-3-Clause
-->

# toyboxes

*Raspberry Pi kiosk toys for small children, each in a box.*

[![ci](https://github.com/safl/toyboxes/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/safl/toyboxes/actions/workflows/ci.yml)
[![image](https://github.com/safl/toyboxes/actions/workflows/image.yml/badge.svg?branch=main)](https://github.com/safl/toyboxes/actions/workflows/image.yml)
[![Documentation](https://img.shields.io/badge/docs-safl.dk%2Ftoyboxes-blue)](https://safl.dk/toyboxes)

Two apps for a Raspberry Pi 4, each with a Raspberry Pi OS Trixie image that
boots straight into it: **readalongbox**, a player for read-along books and
audiobooks from cassette tapes, started by placing a book or a card on an
RFID reader, and **smashbox**, a keyboard smash toy for toddlers. Both images
mount their root filesystem read-only, so the boxes are switched off by
pulling the plug. The images are published with each
[release](https://github.com/safl/toyboxes/releases).

## The first readalongbox

The first readalongbox is built into a wooden chest, run from a USB power bank
through an inline switch, with the Stream Deck Mini on a cloth-covered board
and the RFID reader under it. At start the deck shows its night sky; a book
placed on the board opens with its cover across the deck.

| | |
|---|---|
| ![The closed chest](docs/src/readalongbox/photos/chest-closed.jpg) | ![The Stream Deck showing the night sky at start](docs/src/readalongbox/photos/night-sky.jpg) |
| ![A book open and playing](docs/src/readalongbox/photos/playing.jpg) | ![The Stream Deck with the book's cover, page one of 14](docs/src/readalongbox/photos/deck.jpg) |

## Documentation

The apps, making books from tapes, building and flashing the images, and the
read-only root are described at:

### -> <https://safl.dk/toyboxes>

## License

The code is BSD-3-Clause, see `LICENSE`. The recorded sounds under
`apps/smashbox/assets/sounds/` carry their own licenses, listed in
`apps/smashbox/assets/sounds/ATTRIBUTIONS.md`.
