from gmgn3 import Result, parse_gmgn


def main():
    try:
        coin_address: str = "39CwyXLmvLboGnvfxQWBmpysBugSdKxyJkg7MtYQ3w2e"
        result: Result = parse_gmgn(coin_address)

        print(">>>> result:", result)
    except Exception as e:
        print(f"Exception: {e}")


if __name__ == "__main__":
    main()
