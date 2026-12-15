#!/bin/bash
# Fetch the scan of a PRINTED page number from an archive.org book item, so a corpus quote can be checked on the image.
# Each item's leaf offset (scan number minus printed page) is recorded in tools/archive_offsets.tsv once measured;
# unknown items: fetch a guess, read the page number on it, then record the offset. Saved in its own folder (untrusted).
# Written 2026-10-27 after guessing +3 for the Racanabali (it is +2) cost a wasted download.
# usage: bash tools/archive_page.sh ITEM PRINTED_PAGE [OFFSET]   -> ../dl_ITEM/pPAGE.jpg
cd "$(dirname "$0")/.."; I=$1; PG=$2
OFF=${3:-$(awk -F'\t' -v i="$I" '$1==i {print $2}' tools/archive_offsets.tsv 2>/dev/null)}
[ -z "$OFF" ] && { echo "no offset recorded for $I: pass one (guess), read the page number, then add '$I<TAB>offset' to tools/archive_offsets.tsv"; exit 1; }
D=../dl_$I; mkdir -p $D; n=$((PG + OFF))
curl -sSL -o $D/p$PG.jpg "https://archive.org/download/$I/page/n$n.jpg" && file $D/p$PG.jpg | grep -q JPEG && echo "$D/p$PG.jpg (scan n$n)" || { echo "download failed"; rm -f $D/p$PG.jpg; exit 1; }
