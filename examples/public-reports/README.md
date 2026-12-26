# Experiments built from three public incident reports

Four chaos experiments, each built from an organization's own public incident report. [incident2chaos](../../README.md) turns a labelled incident report into a chaos experiment. The labels follow [its codebook](../../data/codebook.md): a T code for what set the incident off, an F code for each thing that failed. For each report this page gives the author's labels in his own words, what the file does, and what it leaves out.

| Report | Labels | Experiment |
|---|---|---|
| Microsoft Azure, [zonal power issue, South Central US](https://azure.status.microsoft/en-us/status/history/?trackingId=CNF4-N_0), Dec 26, 2024 | T8 facility event; F2 loss of nodes | Chaos Mesh PodChaos: [`azure-south-central-us-2024-12-26.f2.chaos-mesh.yaml`](azure-south-central-us-2024-12-26.f2.chaos-mesh.yaml) |
| Red Hat, [Quay.io Push/Pull Degraded](https://status.redhat.com/incidents/rgf6sx9lcjyd), Apr 21, 2026 | T1 code change; F1 pod crash | Krkn kill-pods: [`red-hat-quay-2026-04-21.f1.krkn.yaml`](red-hat-quay-2026-04-21.f1.krkn.yaml) |
| IBM Cloud, [Failures accessing and managing Cloud services across multiple regions](https://cloud.ibm.com/status/incident-reports), Jun 2 and Jun 4, 2025 | T1 code change; F16 internal dependency unavailable (primary); F20 overload or retry storm | Krkn pod network filter: [`ibm-cloud-2025-06-02.f16.krkn.yaml`](ibm-cloud-2025-06-02.f16.krkn.yaml); Krkn HTTP load: [`ibm-cloud-2025-06-02.f20.krkn.yaml`](ibm-cloud-2025-06-02.f20.krkn.yaml) |

Three files target the pods labelled `app=my-service` in the namespace `shop`, and the F20 file sends its load to `http://my-service.shop.svc.cluster.local/`. Change the label, the namespace and that address to your own before you run one, and run it only on a system you own and may test. The two other YAML files hold the labels of the Red Hat and IBM reports as the tool reads them.

## Microsoft Azure, Dec 26, 2024

One of the 437 reports of [the dataset](../../dataset/README.md), row P18. The author's note on it (F3 is the loss of a whole zone):

> What happened: only one of three halls lost nodes. Use F2; F3 overstates the loss. Retain T8.

What the file does: every target pod is made unavailable for 60 seconds, which stands in for the loss of the nodes under it.

What it leaves out: the power fault itself, and everything that survived. It fails every replica at once and moves none to another node, while the report's zone lost the nodes of one hall. For a partial loss, set `mode: fixed-percent` with a value.

## Red Hat, Apr 21, 2026

Not in the dataset. The author's labels:

> In scope. Paragraph 1, sentences 2 and 3 of the May 15, 2026 postmortem describe about 12 minutes without pulls or pushes. Pushes remained unavailable for roughly 70 more minutes.
>
> T1, code change. Paragraph 1, sentence 1 identifies the deployment that upgraded a dependency and exposed an existing incompatibility.
>
> F1, pod crash, is primary. The same sentence says the application pods crashed during startup. The regional failover was a recovery action. It does not establish a regional outage.

What the file does: one target pod is deleted, and Krkn waits up to 120 seconds for a healthy one to take its place.

What it leaves out: the crash at startup. A killed pod comes back healthy, while in the report the new pods could not start. To come closer, deploy a version of your service that exits at startup.

## IBM Cloud, Jun 2 and Jun 4, 2025

Not in the dataset. The report is INC9125645 on the page linked above, a PDF, and the page numbers are the PDF's. The author's labels:

> I would code one report covering both the Jun 2 and Jun 4, 2025 incidents. IBM’s final report, INC9125645, revision 5, was released Jun 12, 2025. Jun 11, 2025 was an interim update.
>
> In scope. Page 1, “What happened,” sentence 1 describes lost access to cloud services and management functions in both incidents.
>
> T1, code change. The final update on page 2 ties both incidents to the May 28, 2025 Cloud Logs change. The corrective actions document the rollback.
>
> F16, internal dependency unavailable, is primary. Page 1, “What we have learned,” sentence 4 links the cross-region Identity and Access Management (IAM) failure to the loss of cloud access.
>
> F20, overload and retries. Sentences 3 and 4 describe spikes in traffic with larger requests. Page 3, timeline entry 3 explains how retries sustained the overload. F20 explains why IAM failed. F16 explains the breadth of customer impact.

What the F16 file does: for 20 seconds one target pod loses its outgoing connections on port 443. The tool writes this file with the ports of MySQL and PostgreSQL. The port was changed afterwards, because the dependency in this report is an identity service whose public API is served over HTTPS. The comments at the top of the file keep the tool's own lines.

What it leaves out: the other callers. In the report callers across regions lost the identity service, and here one pod does. Port 443 also blocks every other HTTPS call that pod makes.

What the F20 file does: two pods send your service 500 requests a second each for 20 seconds.

What it leaves out: the larger requests and the retries, which depend on your clients. In the report the overloaded service was the identity service, so point the load at yours.

## How they were tested

All four files ran on Dec 25, 2026 (UTC) on a kind cluster of three nodes with Kubernetes 1.35.8 and the two test services of `tools/e2e/app.yaml`.

| File | Run by | What was seen |
|---|---|---|
| Microsoft, F2 | Chaos Mesh 2.8.10 | Both pods selected, the fault injected, and both recovered after the 60 seconds |
| Red Hat, F1 | Krkn, commit 4d67540 | One pod deleted and replaced by a ready one in 1.7 seconds |
| IBM, F16 | Krkn, commit 4d67540 | Connections from the target pod to port 443 got no answer while the filter ran, and its connections to port 80 went on; the other pod was untouched |
| IBM, F20 | Krkn, commit 4d67540 | 20,000 requests at 1,000 a second, all answered: this small service was not overloaded |

These runs show that each file does what this page says. They do not show that it reproduces the incident.

## How this was made

Yogesh Ramaswamy labelled the Red Hat and IBM reports himself, before any experiment existed, and gave the sentence of the report behind each label. He had checked the labels of the Microsoft report for the dataset and changed its fault from F3 to F2. He wrote the Krkn mapping lines behind the Red Hat and IBM files and checked the Chaos Mesh line behind the Microsoft file. He chose port 443 for the IBM F16 file.

**AI use.** Claude, a large language model from Anthropic, had proposed the first labels of the Microsoft report. It ran the tool, proposed the change of port in the F16 file and made it, ran the four files on the cluster and wrote this page around the author's answers.
