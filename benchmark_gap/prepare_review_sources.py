# prepare_review_sources.py: for each row of the implementation-level review, finds the lines that carry the
# flag in the benchmark's own files and in the OpenTelemetry demo at the version the row is read against,
# and writes implementation_review_sources.csv. Nothing here labels a row: it only locates lines.
# Usage: python3 -I prepare_review_sources.py <demo_git_dir> <sregym_dir> <aiopslab_dir> <rows_csv> <out_csv>
# <demo_git_dir> is a clone of open-telemetry/opentelemetry-demo holding the tags 2.2.0 and 3.1.0;
# <sregym_dir> and <aiopslab_dir> are checkouts at the pinned commits named in gap_table_rows.csv.
import csv, re, subprocess, sys, os
DEMO, SREGYM, AIOPS, ROWS_CSV, OUT = sys.argv[1:6]
SREGYM_PIN = "148dded7ca2737ded1085e7dc7bbf2a8fcfe7861"; AIOPS_PIN = "576c3f080c7ae2459a972afd4a2f8d5f01828430"
DEMO_TAGS = {"2.2.0": "b74a7bc7bbe66099c61951f42b24dab8b6f02d18", "3.1.0": "dedc0178918e260823323b8d95005a8cb924b007"}
REVIEW = {59: ("sregym", "paymentFailure"), 141: ("sregym", "productCatalogFailure"), 182: ("sregym", "adFailure"),
          22: ("sregym", "cartFailure"), 58: ("sregym", "adManualGc"), 108: ("sregym", "failedReadinessProbe"),
          164: ("sregym", "imageSlowLoad"), 50: ("sregym", "kafkaQueueProblems"), 191: ("sregym", "paymentUnreachable"),
          45: ("aiopslab", "recommendationCacheFailure"), 68: ("aiopslab", "paymentUnreachable"),
          97: ("aiopslab", "kafkaQueueProblems"), 98: ("aiopslab", "adManualGc"), 100: ("aiopslab", "paymentFailure"),
          103: ("aiopslab", "imageSlowLoad"), 138: ("aiopslab", "productCatalogFailure"), 226: ("aiopslab", "adFailure"),
          244: ("aiopslab", "cartFailure")}
SREGYM_FILE = {"paymentFailure": "payment_service_failure.py", "productCatalogFailure": "product_catalog_failure.py",
               "adFailure": "ad_service_failure.py", "cartFailure": "cart_service_failure.py", "adManualGc": "ad_service_manual_gc.py",
               "failedReadinessProbe": "failed_readiness_probe.py", "imageSlowLoad": "image_slow_load.py",
               "kafkaQueueProblems": "kafka_queue_problems.py", "paymentUnreachable": "payment_service_unreachable.py"}
# For each flag: (path in the demo, pattern of the first line, pattern of the last line)
ANCHORS = {
 "paymentFailure": [("src/payment/charge.js", r'getNumberValue\("paymentFailure"', r"throw new Error\('Payment request failed")],
 "productCatalogFailure": [("src/product-catalog/main.go", r"checkProductFailure\(ctx, req\.Id\)", r"Product Catalog Fail Feature Flag Enabled")],
 "adFailure": [("src/ad/src/main/java/oteldemo/AdService.java", r"getBooleanValue\(AD_FAILURE", r"StatusRuntimeException\(Status\.UNAVAILABLE\)")],
 "cartFailure": [("src/cart/src/services/CartService.cs", r'"cartFailure"', r"_badCartStore\.EmptyCartAsync"),
                 ("src/cart/src/Program.cs", r"badhost:1234", r"badhost:1234")],
 "adManualGc": [("src/ad/src/main/java/oteldemo/AdService.java", r"getBooleanValue\(AD_MANUAL_GC_FEATURE_FLAG", r"gct\.doExecute\(\)"),
                ("src/ad/src/main/java/oteldemo/problempattern/GarbageCollectionTrigger.java", r"public void doExecute", r"super\.finalize\(\)")],
 "failedReadinessProbe": [("src/cart/src/services/HealthCheckService.cs", r'"failedReadinessProbe"', r'Unhealthy\("connection failed"\)')],
 "imageSlowLoad": [("src/frontend/components/ProductCard/ProductCard.tsx", r"useNumberFlagValue\('imageSlowLoad'", r"x-envoy-fault-delay-request"),
                   ("src/frontend-proxy/envoy.tmpl.yaml", r"envoy\.filters\.http\.fault", r"header_delay")],
 "kafkaQueueProblems": [("src/checkout/main.go", r'getIntFeatureFlag\(ctx, "kafkaQueueProblems"\)|flags\.KafkaQueueProblems\.Value', r"for i := 0; i < ffValue; i\+\+|for range ffValue"),
                        ("src/fraud-detection/src/main/kotlin/frauddetection/main.kt", r'getFeatureFlagValue\("kafkaQueueProblems"\)', r"Thread\.sleep\(1000\)")],
 "paymentUnreachable": [("src/checkout/main.go", r'isFeatureFlagEnabled\(ctx, "paymentUnreachable"\)|flags\.PaymentUnreachable\.Value', r"mustCreateClient\(badAddress\)")],
 "recommendationCacheFailure": [("src/recommendation/recommendation_server.py", r'check_feature_flag\("recommendationCacheFailure"\)', r"cached_ids = cached_ids \+ cached_ids\[")],
}
def demo(tag, path):
    return subprocess.run(["git", "-C", DEMO, "show", "%s:%s" % (tag, path)], capture_output=True, text=True, check=True).stdout.split("\n")
def span(lines, a, b, what):
    s = next((i for i, l in enumerate(lines) if re.search(a, l)), None)
    assert s is not None, ("first line not found", what, a)
    e = next((i for i in range(s, len(lines)) if re.search(b, lines[i])), None)
    assert e is not None, ("last line not found", what, b)
    return "L%d" % (s + 1) if s == e else "L%d-%d" % (s + 1, e + 1)
def flag_lines(tag, flag):
    L = demo(tag, "src/flagd/demo.flagd.json")
    s = next(i for i, l in enumerate(L) if re.match(r'\s*"%s": \{' % flag, l))
    ind = len(L[s]) - len(L[s].lstrip())
    e = next(i for i in range(s + 1, len(L)) if re.match(r"\s{%d}\}" % ind, L[i]))
    return "src/flagd/demo.flagd.json L%d-%d" % (s + 1, e + 1)
rows = {int(r["row"]): r for r in csv.DictReader(open(ROWS_CSV, encoding="utf-8"))}
out = []
for n in sorted(REVIEW):
    bench, flag = REVIEW[n]; r = rows[n]
    tag = "2.2.0" if bench == "sregym" else "3.1.0"
    assert (bench == "sregym") == r["set"].startswith("sregym") and (bench == "aiopslab") == (r["set"] == "aiopslab"), (n, r["set"])
    parts = []
    if bench == "sregym":
        assert r["commit"] == SREGYM_PIN
        p = "sregym/conductor/problems/" + SREGYM_FILE[flag]
        L = open(os.path.join(SREGYM, p), encoding="utf-8").read().split("\n")
        assert any('"%s"' % flag in l for l in L), (n, flag, "flag not named in the problem file")
        if flag == "failedReadinessProbe":  # this problem also patches a readiness probe onto the cart after the flag call: the span runs through that patch
            k = next(i for i, l in enumerate(L) if "kubectl patch deployment" in l)
            e = next(i for i in range(k, len(L)) if re.match(r"\s*\)\s*$", L[i]))
            s0 = next(i for i, l in enumerate(L) if re.search(r"def inject_fault", l))
            assert s0 < k and any("readinessProbe" in l for l in L[s0:e + 1])
            parts.append("SREGym %s L%d-%d" % (p, s0 + 1, e + 1))
        else:
            parts.append("SREGym %s %s" % (p, span(L, r"def inject_fault", r"self\.injector\.inject_fault\(", p)))
        I = open(os.path.join(SREGYM, "sregym/generators/fault/inject_otel.py"), encoding="utf-8").read().split("\n")
        parts.append("SREGym sregym/generators/fault/inject_otel.py %s" % span(I, r"def inject_fault", r'\["defaultVariant"\] = variant', "inject_otel"))
        pin = "SREGym %s; OpenTelemetry demo 2.2.0 (%s), the version SREGym's pinned chart 0.40.4 deploys" % (SREGYM_PIN, DEMO_TAGS["2.2.0"])
    else:
        assert r["commit"] == AIOPS_PIN and r["name"] == flag, (n, r["name"], flag)
        parts.append("AIOpsLab " + r["source"].replace("P/", "aiopslab/orchestrator/problems/").replace("G/", "aiopslab/generators/fault/"))
        pin = "AIOpsLab %s; OpenTelemetry demo 3.1.0 (%s) through chart 0.42.4, his reference version; AIOpsLab installs the chart with no version" % (AIOPS_PIN, DEMO_TAGS["3.1.0"])
    parts.append("demo %s %s" % (tag, flag_lines(tag, flag)))
    for path, a, b in ANCHORS[flag]:
        parts.append("demo %s %s %s" % (tag, path, span(demo(tag, path), a, b, (n, path))))
    out.append({"row": n, "set": r["set"], "id": r["id"], "flag": flag, "demo_version": tag, "supporting_source": "; ".join(parts), "pinned_revision": pin})
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out), "rows written")
