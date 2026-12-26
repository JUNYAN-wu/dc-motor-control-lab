import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from motorlab.experiments import convergence, tune
from motorlab.model import simulate
from motorlab.web import Handler


class ExperimentTests(unittest.TestCase):
    def test_convergence(self):
        results = convergence()
        errors = [r["max_speed_difference_rad_s"] for r in results]
        self.assertTrue(all(a > b for a, b in zip(errors, errors[1:])))

    def test_tuning_includes_baseline(self):
        result = tune()
        self.assertEqual(result["candidates"], 30)
        self.assertLessEqual(result["score"], result["baseline_score"])

    def test_unknown_method(self):
        with self.assertRaises(ValueError):
            simulate(method="unknown")


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_page(self):
        with urlopen(self.url) as response:
            self.assertIn(b"<canvas", response.read())

    def test_simulate(self):
        request = Request(self.url + "/simulate", data=b'{"kp": 0.8}',
                          headers={"Content-Type": "application/json"})
        with urlopen(request) as response:
            result = json.load(response)
        self.assertIn("metrics", result)
        self.assertGreater(len(result["rows"]), 100)

    def test_reject_invalid(self):
        request = Request(self.url + "/simulate", data=b'{"kp": -1}')
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 400)
