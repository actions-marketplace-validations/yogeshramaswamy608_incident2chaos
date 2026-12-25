"""The files of examples/public-reports are what the tool writes from the coded reports, but for the one port the page names."""

from pathlib import Path

import yaml

from incident2chaos.generate import experiments, load_report, render, report_from_corpus
from incident2chaos.recipes import Target

FOLDER = Path(__file__).resolve().parents[1] / "examples" / "public-reports"


def documents(name):
    return [d for d in yaml.safe_load_all((FOLDER / name).read_text(encoding="utf-8")) if d]


def scenario(report, fault):
    target = Target(namespace="shop", label="app=my-service", service="my-service", duration_seconds=20)
    items = experiments(load_report(FOLDER / report), tool="krkn", target=target, all_faults=True)
    return [i.manifests[0].document for i in items if i.fault == fault][0]


def test_red_hat_f1():
    assert documents("red-hat-quay-2026-04-21.f1.krkn.yaml")[0] == scenario("red-hat-quay-2026-04-21.yaml", "F1")


def test_ibm_f20():
    assert documents("ibm-cloud-2025-06-02.f20.krkn.yaml")[0] == scenario("ibm-cloud-2025-06-02.yaml", "F20")


def test_ibm_f16_differs_in_the_port_only():
    written = scenario("ibm-cloud-2025-06-02.yaml", "F16")
    kept = documents("ibm-cloud-2025-06-02.f16.krkn.yaml")[0]
    assert written[0].pop("ports") == [3306, 5432] and kept[0].pop("ports") == [443]
    assert kept == written


def test_azure_f2():
    report = report_from_corpus("P18")
    items = experiments(report, target=Target(namespace="shop", label="app=my-service"))
    written = [d for d in yaml.safe_load_all(render(report, items, "chaos-mesh")) if d][0]
    kept = documents("azure-south-central-us-2024-12-26.f2.chaos-mesh.yaml")[0]
    for document in (written, kept):
        document["metadata"]["annotations"].pop("incident2chaos.io/version")
    assert kept == written
