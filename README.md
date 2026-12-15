# Customer Invites

List the customers to invite to the Dublin office: by default, everyone within
100 km of latitude `53.339428`, longitude `-6.257664`. The script computes
great-circle distance using the haversine formula and includes customers on the
distance boundary. It prints matching user IDs and names, sorted by numeric ID.

## Usage

Requires Python 3.10 or newer. No runtime dependencies are needed. From the
repository root:

```sh
python3 src/filter_customers.py                            # 100 km, bundled sample
python3 src/filter_customers.py 200                        # 200 km, bundled sample
python3 src/filter_customers.py 100 path/to/customers.jsonl # 100 km, your file
python3 src/filter_customers.py --help
```

The optional limit is a finite, nonnegative number in kilometers. Relative
input paths are resolved from your current directory. When you omit the path,
the script uses [`data/gistfile1.txt`](data/gistfile1.txt) wherever you run it from.

## Input and output

Supply a UTF-8 [JSON Lines](https://jsonlines.org/) file with one customer object
per line. For example:

```json
{"user_id": 42, "name": "Alex Example", "latitude": "53.3", "longitude": -6.3}
```

- `user_id` must be a JSON integer.
- `name` must be a nonblank string containing only printable characters.
- `latitude` and `longitude` may be JSON numbers or numeric strings. Latitude
  must be between −90 and 90, longitude between −180 and 180.

Example output:

```text
User ID: 42 Name : Alex Example
```

No matches is a successful run with no output. An unreadable file, invalid
encoding, or malformed record produces a nonzero exit and a diagnostic on
standard error, without printing a partial invitation list. Record errors
identify the line without echoing the customer record. The script runs
locally and does not upload or modify the input. Keep real customer data
and generated invitation lists out of Git.

## Development

```sh
python3 -m unittest discover -s tests -v
python3 -m pip install ruff==0.11.13  # in a virtual environment
python3 -m ruff check .
```

The GitHub Actions workflow runs the tests and lint checks on Python 3.10 and
3.14. This project is licensed under the [MIT License](LICENSE).

## Documentation

- [Wiki](https://github.com/sumoward/customer_invites/wiki) — project notes and AI lessons learned. In-repo seed pages are under [`wiki/`](wiki/Home.md) until published to the GitHub wiki.
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- Licence: MIT — see [`LICENSE`](LICENSE).
