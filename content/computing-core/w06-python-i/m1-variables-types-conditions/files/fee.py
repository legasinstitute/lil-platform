"""KFL small-delivery fee calculator. Complete calculate_fee and main."""

BASE_FEE = {"Bo": 450, "Kenema": 600, "Makeni": 380, "Port Loko": 300}


def calculate_fee(route, weight_kg, urgent):
    """Return the fee as an int, or raise ValueError with a clear message."""
    # TODO: implement the rules in fee-rules.md
    raise NotImplementedError


def main():
    # TODO: ask for route, weight and urgent (y/n); validate; print the fee
    pass


if __name__ == "__main__":
    main()
