from mimo_reviewer.diff_utils import filter_reviewable, parse_diff

SAMPLE_DIFF = """diff --git a/app.py b/app.py
index e69de29..b6fc4c6 100644
--- a/app.py
+++ b/app.py
@@ -0,0 +1,5 @@
+def login(user, password):
+    query = "SELECT * FROM users WHERE u='" + user + "' AND p='" + password + "'"
+    db.execute(query)
+    return True
+
"""


def test_parse_diff_basic():
    changes = parse_diff(SAMPLE_DIFF)
    assert len(changes) == 1
    assert changes[0].path == "app.py"
    assert changes[0].added_lines == 5
    assert changes[0].removed_lines == 0


def test_filter_reviewable_drops_oversized():
    changes = parse_diff(SAMPLE_DIFF)
    reviewable = filter_reviewable(changes, max_lines=2)
    assert reviewable == []


def test_filter_reviewable_keeps_normal():
    changes = parse_diff(SAMPLE_DIFF)
    reviewable = filter_reviewable(changes, max_lines=100)
    assert len(reviewable) == 1
