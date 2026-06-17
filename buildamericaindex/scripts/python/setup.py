from __future__ import annotations

from buildamericaindex.government.bps import CensusBPSDataset


def main() -> None:
    client = CensusBPSDataset()
    print(client.state_monthly_url(2026, 4))
    print(client.cbsa_monthly_url(2026, 4))


if __name__ == "__main__":
    main()
