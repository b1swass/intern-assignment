"""Task 2: fetch posts from a public REST API with robust error handling.

Run from the project root with:
    python task2_api_client.py

To exercise the offline/fallback path, point the script at a bad URL:
    python task2_api_client.py --url https://jsonplaceholder.typicode.com/invalid-endpoint
"""

import argparse
import logging

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

API_URL = "https://jsonplaceholder.typicode.com/posts"
REQUEST_TIMEOUT = 10
POSTS_TO_KEEP = 5


def get_mock_posts():
    """Return two local documents so downstream code can keep running."""
    logger.warning("API unavailable - using 2 fallback mock documents.")
    return [
        {
            "id": 9001,
            "title": "Unable to access company account",
            "body": "I cannot log in to my company account.\nPlease help.",
        },
        {
            "id": 9002,
            "title": "Internet connection problem",
            "body": "The office internet connection is not working.",
        },
    ]


def fetch_posts(url=API_URL, timeout=REQUEST_TIMEOUT):
    """Fetch posts from ``url`` and return the raw list.

    Any network, HTTP, or JSON failure is logged and a small local fallback
    list is returned instead of raising, so the caller never crashes.
    """
    logger.info("Requesting posts from %s (timeout=%ss)", url, timeout)

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()

        posts = response.json()
        if not isinstance(posts, list):
            raise ValueError("Expected the API to return a JSON list.")

        logger.info("Request succeeded: received %d posts.", len(posts))
        return posts

    except requests.exceptions.Timeout:
        logger.error("Request timed out after %s seconds.", timeout)
    except requests.exceptions.ConnectionError:
        logger.error("Connection error: could not reach %s", url)
    except requests.exceptions.HTTPError as error:
        logger.error("HTTP error returned by the API: %s", error)
    except ValueError as error:
        logger.error("Could not decode the API response as JSON: %s", error)
    except requests.exceptions.RequestException as error:
        logger.error("Unexpected request failure: %s", error)

    return get_mock_posts()


def transform_posts(posts):
    """Convert raw posts into clean document dictionaries."""
    documents = []

    for post in posts[:POSTS_TO_KEEP]:
        title = str(post.get("title") or "").strip()
        body = str(post.get("body") or "")
        content = body.replace("\n", " ").strip()

        documents.append(
            {
                "doc_id": post.get("id"),
                "title": title,
                "content": content,
                "word_count": len(body.split()),
            }
        )

    return documents


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--url",
        default=API_URL,
        help=f"Posts endpoint to call (default: {API_URL})",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=REQUEST_TIMEOUT,
        help=f"Request timeout in seconds (default: {REQUEST_TIMEOUT})",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    posts = fetch_posts(url=args.url, timeout=args.timeout)
    documents = transform_posts(posts)

    logger.info("Prepared %d clean documents.", len(documents))
    for document in documents:
        print(document)


if __name__ == "__main__":
    main()
