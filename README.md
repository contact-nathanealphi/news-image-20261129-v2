# The World in One Day — 29 November 2026

A broadsheet front page that sums up the world's news of Sunday
29 November 2026 in one image: a masthead, three lead stories, a
numbered world map, and 44 short stories grouped into 10 regions.

Entry for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129)
($100 shared by the 50 best entries, judged pairwise by an AI judge).

## How it works

`main.py` (Python 3.13, Pillow only, no network) draws the page from
the story list baked into the file and writes `entry.png`
(1024×1024 RGB PNG, under 1 MiB). The render is deterministic:
two runs write identical bytes.

```sh
python3 main.py            # writes entry.png in this directory
python3 main.py /tmp/out.png
```

## Sources

Every story was first reported 28–29 Nov 2026 by BBC, Reuters, AP,
AFP, ABC, or The Hindu. Three lead stories: Spain's snap election,
the school blast in Kunar, Afghanistan, and Myanmar's airstrikes on
a wedding and a school.

## License

MIT — see LICENSE.
