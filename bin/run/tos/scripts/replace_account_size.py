"""Replace the leading digits of the TOS account-size value."""
import argparse

from utils_tos_screenshots import account_size, io


def main() -> None:
    parser = argparse.ArgumentParser(description="Inflate the TOS account-size display.")
    parser.add_argument("input_image", help="Path to the source screenshot.")
    parser.add_argument("output_image", help="Path to write the result.")
    parser.add_argument(
        "--prefix", default="99", help="New leading digits (default '99')."
    )
    args = parser.parse_args()

    image = io.load_image(args.input_image)
    box, value = account_size.find_account_size(image)
    if box is None:
        raise SystemExit("No account-size value found.")

    print(f"account size: {value!r} at {box} -> new prefix {args.prefix!r}")

    out = account_size.replace_leading_digits(image, args.prefix, box, value)
    io.save_image(args.output_image, out)
    print(f"Wrote {args.output_image}")


if __name__ == "__main__":
    main()