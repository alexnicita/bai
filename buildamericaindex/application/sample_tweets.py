from __future__ import annotations

from dataclasses import dataclass

from buildamericaindex.government.bps import CensusBPSDataset
from buildamericaindex.government.census import CensusPermitsDataset
from buildamericaindex.objects import PermitRecord
from buildamericaindex.utils.utils import format_int, format_month


DEFAULT_STATE_NAMES = ("Texas", "California")
DEFAULT_CBSA_NAMES = (
    "Austin-Round Rock-San Marcos, TX",
    "San Francisco-Oakland-Fremont, CA",
)
DEFAULT_SAN_DIEGO_CBSA = "San Diego-Chula Vista-Carlsbad, CA"


@dataclass(frozen=True)
class SampleTweet:
    title: str
    text: str
    source_urls: tuple[str, ...]

    @property
    def length(self) -> int:
        return len(self.text)


class GovernmentSampleTweetBuilder:
    """Build X-ready sample posts from reproducible government data."""

    def __init__(self, source: CensusPermitsDataset | None = None) -> None:
        self.source = source or CensusBPSDataset()

    def housing_permit_tweets(
        self,
        year: int,
        month: int,
        state_names: tuple[str, str] = DEFAULT_STATE_NAMES,
        cbsa_names: tuple[str, str] = DEFAULT_CBSA_NAMES,
        san_diego_name: str = DEFAULT_SAN_DIEGO_CBSA,
    ) -> list[SampleTweet]:
        state_current = self.source.fetch_permits(year, month, "state", "current_month")
        cbsa_current = self.source.fetch_permits(year, month, "cbsa", "current_month")

        left_state = find_record(state_current, state_names[0])
        right_state = find_record(state_current, state_names[1])

        left_cbsa = find_record(cbsa_current, cbsa_names[0])
        right_cbsa = find_record(cbsa_current, cbsa_names[1])
        san_diego = find_record(cbsa_current, san_diego_name)

        month_label = format_month(year, month)
        short_month_label = _short_month_label(year, month)

        tweets = [
            SampleTweet(
                title="Data",
                text=(
                    f"In {month_label}, {left_state.name} authorized "
                    f"{format_int(left_state.total_units)} new private housing units. "
                    f"{right_state.name} authorized "
                    f"{format_int(right_state.total_units)}.\n\n"
                    f"Austin authorized {format_int(left_cbsa.total_units)}. "
                    "San Francisco, Oakland, and Berkeley authorized "
                    f"{format_int(right_cbsa.total_units)}.\n\n"
                    "Some places turn demand into doors. Others turn it into scarcity."
                ),
                source_urls=_source_urls(left_state, left_cbsa),
            ),
            SampleTweet(
                title="Satire",
                text=(
                    "OFFICE OF TOMORROW PREVENTION: We regret to report that "
                    f"San Diego authorized {format_int(san_diego.total_units)} "
                    f"new housing units in {short_month_label}. Officials are "
                    "responding swiftly with a character hearing, coastal impact "
                    "study, and an emergency task force to decide if apartments "
                    "should be households.\n\n"
                    "The future has been delegated to committee."
                ),
                source_urls=_source_urls(san_diego),
            ),
            SampleTweet(
                title="Philosophy",
                text=(
                    "America is not a museum.\n\n"
                    "Our build rate is not just a housing statistic. It is a measure "
                    "of whether the American Dream is still allowed a physical address."
                ),
                source_urls=(),
            ),
        ]

        return tweets


def render_sample_tweets_markdown(
    tweets: list[SampleTweet], year: int, month: int
) -> str:
    lines = [
        "# Government-Data Sample Tweets",
        "",
        f"Generated from U.S. Census Building Permits Survey data for {format_month(year, month)}.",
        "",
    ]
    for index, tweet in enumerate(tweets, start=1):
        lines.extend(
            [
                f"## {index}. {tweet.title}",
                "",
                f"Length: {tweet.length} characters",
                "",
                "```text",
                tweet.text,
                "```",
                "",
                "Sources:",
            ]
        )
        if tweet.source_urls:
            for url in tweet.source_urls:
                lines.append(f"- {url}")
        else:
            lines.append("- None; framing post, no external data claim.")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def find_record(records: list[PermitRecord], name: str) -> PermitRecord:
    target = _normalize(name)
    for record in records:
        if _normalize(record.name) == target:
            return record
    raise ValueError(f"No permit record found for {name!r}")


def _source_urls(*records: PermitRecord) -> tuple[str, ...]:
    urls: list[str] = []
    for record in records:
        if record.source_url not in urls:
            urls.append(record.source_url)
    return tuple(urls)


def _normalize(value: str) -> str:
    return " ".join(value.strip().lower().split())


def _short_month_label(year: int, month: int) -> str:
    return format_month(year, month).split()[0]
