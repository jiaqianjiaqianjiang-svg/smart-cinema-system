from runtime import port as mapped_port
"""HTTP smoke test against a schedule service connected to the real MySQL database.

Run after the Compose schedule service is healthy. Each run creates two movies,
two halls and three showtimes, leaving them in the demo database as evidence.
"""

import argparse
import json
import threading
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta


def request(base_url, method, path, body=None):
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def expect_status(result, expected, label):
    status, body = result
    if status != expected:
        raise AssertionError(f"{label}: expected HTTP {expected}, got {status}: {body}")
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=f"http://127.0.0.1:{mapped_port(8081)}")
    args = parser.parse_args()
    base = args.base_url

    expect_status(request(base, "GET", "/actuator/health"), 200, "health")
    title = "MySQL 并发验收 " + uuid.uuid4().hex[:8]
    movie = expect_status(
        request(base, "POST", "/api/admin/movies", {
            "title": title, "duration": 120, "genre": "测试", "description": "实库验收"
        }), 201, "create movie"
    )
    movie_id = movie["id"]
    expect_status(request(base, "GET", f"/api/admin/movies/{movie_id}"), 200, "read movie")
    other_movie = expect_status(request(base, "POST", "/api/admin/movies", {
        "title": title + " B", "duration": 120, "genre": "测试"
    }), 201, "create other movie")
    hall_ids = []
    for suffix in ("A", "B"):
        hall = expect_status(request(base, "POST", "/api/admin/cinemas/1/halls", {
            "name": title + " " + suffix, "rowsCount": 2, "seatsPerRow": 3
        }), 201, "create isolated test hall")
        hall_ids.append(hall["id"])

    day = (datetime.now() + timedelta(days=30)).date()
    start = datetime.combine(day, datetime.min.time()).replace(hour=10)
    showtime = {
        "movieId": movie_id,
        "hallId": hall_ids[0],
        "startTime": start.isoformat(timespec="seconds"),
        "price": 35.00,
    }
    gate = threading.Barrier(3)

    def create_at_same_time(candidate_movie):
        gate.wait(timeout=10)
        return request(base, "POST", "/api/admin/showtimes", dict(showtime, movieId=candidate_movie))

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(create_at_same_time, movie_id)
        second = pool.submit(create_at_same_time, other_movie["id"])
        gate.wait(timeout=10)
        concurrent = [first.result(timeout=20), second.result(timeout=20)]
    codes = sorted(status for status, _ in concurrent)
    if codes != [201, 409]:
        raise AssertionError(f"same-hall concurrent creation expected [201, 409], got {concurrent}")
    # Use the winning movie for the lifecycle checks below.
    movie_id = next(body["movieId"] for status, body in concurrent if status == 201)
    showtime["movieId"] = movie_id

    recorded = expect_status(
        request(base, "GET", f"/api/admin/showtimes?movieId={movie_id}"), 200, "read showtimes"
    )
    if len(recorded) != 1:
        raise AssertionError(f"expected exactly one committed concurrent showtime, got {recorded}")

    adjacent = dict(showtime, startTime=(start + timedelta(hours=2, minutes=15)).isoformat(timespec="seconds"))
    expect_status(request(base, "POST", "/api/admin/showtimes", adjacent), 201, "adjacent showtime")
    other_hall = dict(showtime, hallId=hall_ids[1])
    expect_status(request(base, "POST", "/api/admin/showtimes", other_hall), 201, "other hall")
    expect_status(request(base, "PUT", f"/api/admin/movies/{movie_id}", {
        "title": title, "duration": 90, "genre": "测试"
    }), 409, "duration change with active showtimes")
    unlisted = request(base, "POST", f"/api/admin/movies/{movie_id}/unlist")
    if unlisted[0] not in (200, 202):
        raise AssertionError(f"unlist expected completed or accepted cancellation, got {unlisted}")
    later = dict(showtime, startTime=(start + timedelta(hours=4)).isoformat(timespec="seconds"))
    expect_status(request(base, "POST", "/api/admin/showtimes", later), 409, "unlisted movie")

    print(json.dumps({
        "result": "PASS",
        "movieId": movie_id,
        "concurrentMovieIds": [movie["id"], other_movie["id"]],
        "hallIds": hall_ids[:2],
        "sameHallConcurrentHttpStatuses": codes,
        "showtimesCreated": 3,
        "database": "verify service DB_URL points to MySQL before reporting this as a MySQL test",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
