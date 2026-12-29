<p align="center">
  <a href="https://shop.beacons.ai/aiengineeringinsider/1870f7c6-db14-49f7-85ac-30ad98c3419b">
    <img src="docs/cover.jpg" width="340" alt="Cover of the book Cracking the Cybersecurity and AI Security Interview 2027: an engraved pangolin on dark green">
  </a>
</p>

<h1 align="center">Cracking the Cybersecurity &amp; AI Security Interview 2027: Labs</h1>

<p align="center">
  One company, one breach, 27 small security programs, and 167 tests.<br>
  Python · Wazuh · Sigma · Zeek data · AWS policies · Kubernetes · RAG and AI agents
</p>

<p align="center">
  <a href="https://shop.beacons.ai/aiengineeringinsider/1870f7c6-db14-49f7-85ac-30ad98c3419b"><b>Get the book</b></a> ·
  <a href="#quick-start">Start</a> ·
  <a href="#solve-the-tidewell-case">The case</a> ·
  <a href="#the-23-labs">Labs</a> ·
  <a href="#run-the-programs">Commands</a> ·
  <a href="#if-something-fails">Help</a>
</p>

This repository has the data, programs, and tests for the book *Cracking the Cybersecurity & AI Security Interview 2027* by AI Engineering Insider.

The programs are short on purpose. You can read each one in a few minutes, change it, and explain it in an interview. The step-by-step guide for each lab is in the book.

## See it work first

An AI support agent wants to give refunds. This program stands between the agent and the tools, and it decides what is allowed. Run it:

```bash
python3 code/ch19/gateway.py
```

```text
read_order  {'order': '1001'}                  allow
read_order  {'order': '1002'}                  deny: not permitted for this user
refund      {'order': '1001', 'amount': 5000}  deny: not permitted for this user
refund      {'order': '1001'}                  deny: bad request (KeyError)
refund      {'order': '1001', 'amount': 20}    wait: a second person must approve
-- lea approves exactly this refund
refund      {'order': '1001', 'amount': 20}    allow
refund      {'order': '1001', 'amount': 20}    deny: limit reached
send_mail   {'to': 'x@evil.example'}           deny: unknown tool
```

Order 1002 belongs to another customer, so the gateway says no. The rule is normal code, outside the model. A clever prompt can change what the agent asks for, but it cannot change this rule.

## Quick start

You need Python 3.10 or newer. Run all commands from the main folder.

**1. Get the code.**

```bash
git clone https://github.com/aiengineeringinsider/cybersecurity-ai-security.git
cd cybersecurity-ai-security
```

If you have the ZIP file from the book, unpack it and open a terminal in that folder instead.

**2. Make a separate Python environment.** On Windows, use `python` and `.venv\Scripts\activate`.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install the packages.**

```bash
python -m pip install cryptography pyyaml pytest "pyjwt[crypto]" requests
```

**4. Run all tests,** to see that your computer is ready.

```bash
python -m pytest -q code
```

The last line should say `167 passed`.

**5. Choose where to begin.**

| You have | Start with |
| --- | --- |
| 10 minutes | The gateway above, then change the refund limit in `gateway.py` and run its tests |
| One evening and only a laptop | [The Tidewell case](#solve-the-tidewell-case) |
| A free afternoon | One of the [four projects](#four-projects) |
| A weekend and only a laptop | Lab 3 (cryptography) or Lab 16 (a small shop) |
| A computer that can run virtual machines | Lab 2, then the labs in order |
| Experience as an AI engineer | Labs 18 and 19 |

## Solve the Tidewell case

> It is Thursday, 12 November 2026, 10:00. Marta, the finance director, says: "A supplier asks why we changed the bank account in our mail. Ben did not write this mail. And Lea has just disconnected his computer."

You lead the investigation. You need Python and these eight files. No lab network, no malware.

| File in `kit/data` | Rows | What it answers |
| --- | --: | --- |
| `login.csv` | 574 | Who logged in, from where, and with which method |
| `process.csv` | 1,213 | Which program started which other program |
| `dns.csv` | 14,063 | Which names the devices asked for |
| `conn.csv` | 16,604 | Which addresses talked, and how many bytes |
| `change.csv` | 4 | Changes of accounts, mail, logs, and hosts |
| `agent.csv` | 915 | What the AI support agent tried, and the decision |
| `staff.csv` | 40 | Person, role, PC, and address |
| `findings.csv` | 404 | Results of the last vulnerability scan |

Answer these questions. For each answer, write the file and the row that prove it.

1. How did the attacker enter, and when?
2. What did they do in the first ten minutes to stay?
3. What happened on Ben's computer, and which regular connection started?
4. How did they reach the servers?
5. How much data left, from which server, and when?
6. How did they try to hide it?
7. Which two strange things in the data are harmless, and how do you know?
8. Is the event of the AI agent on 13 November part of this attack?

Begin with the one fact that is certain, the disconnected computer. Then move backward and forward in time.

> [!WARNING]
> `kit/solutions.py` prints the answers. Work alone first, then compare:
>
> ```bash
> python kit/solutions.py
> ```

When you finish, write it up with the documents in `kit/templates`. A one-page report about this case is a good first item for a portfolio.

## The 23 labs

Each lab has the number of its chapter. The last column shows the program and the tests that you get here. There is no Lab 23, because Chapter 23 is the case above.

💻 = your laptop is enough for the lab. The other labs need virtual machines, a cloud account, a cluster, or an AI model.

### Foundations and core security

| Lab | What you do | Hours | Here |
| --- | --- | --: | --- |
| 1 💻 | Break down a real breach report and find where the chain could break | 3 to 4 | [ch01](code/ch01), 3 tests |
| 2 | Build four network zones with one firewall between them | 8 to 10 | [ch02](code/ch02), 3 tests |
| 3 💻 | Break weak cryptography, then repair it | 6 | [ch03](code/ch03), 4 tests |
| 4 | Run a certificate authority and test a post-quantum handshake | 8 to 10 | [ch04](code/ch04), 2 tests |
| 5 | Set up single sign-on with passkeys | 14 | [ch05](code/ch05), 13 tests |
| 6 | Move from "allow all" to "deny by default" and keep the work running | 8 | [ch06](code/ch06), 3 tests |
| 7 | Run one full vulnerability cycle, with a restore from backup | 10 | [ch07](code/ch07), 2 tests |

### Defense

| Lab | What you do | Hours | Here |
| --- | --- | --: | --- |
| 8 | Collect logs with Wazuh, and prove that a silent source raises an alarm | 10 | [ch08](code/ch08), 4 tests, and [kit/wazuh](kit/wazuh) |
| 9 | Turn three network captures into three timelines | 8 | [ch09](code/ch09), 3 tests |
| 10 | Write ten detection rules, each with tests | 14 | [ch10](code/ch10), 11 tests |
| 11 | Run two threat hunts from idea to result | 8 | [ch11](code/ch11), 3 tests |
| 12 | Respond to a simulated ransomware event with dummy files | 8 | [ch12](code/ch12), 3 tests |
| 13 | Investigate a compromised PC and write the report | 14 | [ch13](code/ch13), 3 tests |

### Cloud and code

| Lab | What you do | Hours | Here |
| --- | --- | --: | --- |
| 14 | Find and close a path in your own cloud account | 12 | [ch14](code/ch14), 6 tests |
| 15 | Harden a Kubernetes cluster and prove it | 12 | [ch15](code/ch15), 3 tests |
| 16 💻 | Find five faults in a small shop and repair each class | 8 | [ch16](code/ch16), 20 tests |
| 17 | Build a pipeline that blocks bad code and signs the good code | 10 | [ch17](code/ch17), 2 tests |

### AI security

| Lab | What you do | Hours | Here |
| --- | --- | --: | --- |
| 18 | Test your own document assistant, add controls, and measure again | 12 | [ch18](code/ch18), 25 tests |
| 19 | Attack your own agent, then harden it until no attack works | 14 | [ch19](code/ch19), 21 tests |
| 20 | Build an assistant that sorts alerts, and compare it with a simple rule | 10 | [ch20](code/ch20), 4 tests |

### Judgment and career

| Lab | What you do | Hours | Here |
| --- | --- | --: | --- |
| 21 | Assess the company against NIST CSF 2.0, and estimate the loss | 6 to 8 | [ch21](code/ch21), 3 tests |
| 22 | Write two threat models that a pipeline can check | 8 | [ch22](code/ch22), 2 tests |
| 24 | Publish your portfolio and practice interviews | 12 | [ch24](code/ch24), 19 tests |

[code/ch25](code/ch25) has five coding exercises from the interview chapter, with 5 tests.

## Four projects

Small projects for your portfolio. Chapter 24 of the book has the steps, and the programs are here.

| Project | Run | What you learn |
| --- | --- | --- |
| Home lab with Kali and virtual machines | See Lab 2 | Zones, firewall rules, and a test table |
| Password strength checker | `python code/ch24/password_check.py` | Why length matters more than symbols |
| SIEM dashboard in Splunk | `python code/ch24/dashboard.py` | The numbers that your four Splunk panels must show |
| Phishing email analyzer | `python code/ch24/phishing.py code/ch24/samples/invoice.eml` | Why a passed SPF check does not make an email safe |

> [!NOTE]
> The dashboard shows a part of the solution of the Tidewell case. Solve the case first.

## Run the programs

Most programs have a small example inside, so you can run them directly:

| Command | What it shows |
| --- | --- |
| `python code/ch02/subnets.py` | Which hosts talk directly, so that the firewall sees nothing |
| `python code/ch03/demo.py` | Three failures of good encryption |
| `python code/ch04/inventory.py` | Which keys to move to post-quantum first |
| `python code/ch05/access_review.py` | Accounts that should not exist |
| `python code/ch06/review_rules.py` | Firewall rules that are too wide or never match |
| `python code/ch07/rank.py` | Why a CVSS 9.8 can wait and a 6.1 cannot |
| `python code/ch08/coverage.py` | Log sources that went silent |
| `python code/ch09/beacon.py` | Connections that repeat like a clock |
| `python code/ch11/rare.py` | Programs that start on almost no computer |
| `python code/ch12/timeline.py` | One timeline in UTC, and the response times |
| `python code/ch18/rag_guard.py` | A search that checks access before the model sees the text |
| `python code/ch20/evaluate.py` | An alert assistant compared with a simple rule |
| `python code/ch21/loss_model.py` | Yearly loss as a range, with and without passkeys |
| `python code/ch24/readiness.py` | How ready you are for four job types. Put in your own scores |

These programs check a file. Use the example first, then your own file:

| Command | What it finds |
| --- | --- |
| `python code/ch01/check_breach.py my-breach.csv` | Gaps in your Lab 1 table. Columns: `time,action,technique,source,prevent,detect` |
| `python code/ch14/policy_check.py code/ch14/deploy-role.json` | Dangerous statements in an AWS policy |
| `python code/ch15/pod_check.py code/ch15/shop.yaml` | Missing security settings in a Kubernetes file. This example is clean |
| `python code/ch17/check_workflow.py code/ch17/risky.yml` | Risky settings in a GitHub Actions file |
| `python code/ch22/check_model.py code/ch22/payment.yaml` | Threats without a control, an owner, or a test |

To test one chapter, write its folder: `python -m pytest -q code/ch19`.

<details>
<summary><b>Certificates: one correct and two that must fail</b></summary>

This makes a small certificate authority in a new folder, `pki-practice`. You need OpenSSL 3.

```bash
sh kit/practice-pki.sh
```

The first check passes. The second fails because the name is wrong, and the third because nobody trusts the root. Both errors are correct. The keys are for practice only, so do not use or publish them.

</details>

<details>
<summary><b>Wazuh: load a decoder, a rule, and the monitors</b></summary>

This is for Lab 8. You need your own Wazuh 5.0 server and its root certificate. The program asks for the password of `admin`.

```bash
python kit/wazuh/load.py https://SIEM01:9200 root-ca.pem
```

It loads the files into a test area, sends two log lines, and goes live only if both results are correct.

</details>

<details>
<summary><b>Create the case data again</b></summary>

If you changed a data file by mistake, this writes the original files again. It overwrites `kit/data`.

```bash
python kit/make_case.py
```

</details>

## What is in the repository

```text
cybersecurity-ai-security
├── code         one folder for each chapter, with programs and tests
├── kit
│   ├── data           the records of the Tidewell case
│   ├── templates      six short documents for real work
│   ├── wazuh          decoder, rule, and monitors for Wazuh 5.0
│   ├── practice-pki.sh
│   ├── make_case.py
│   └── solutions.py   the answers. Open it last
└── docs         the book cover
```

The templates are for an incident timeline, a management report, a repair plan, a risk page, a design answer, and a portfolio page.

## If something fails

| Message | What to do |
| --- | --- |
| `No module named 'yaml'`, `'jwt'`, or `'cryptography'` | Activate the environment, and do step 3 of the quick start again |
| `externally-managed-environment` | You are outside the environment. Do step 2 first |
| `No module named pytest` | The same: activate the environment, then step 3 |
| `IndexError: list index out of range` | The program needs a file. See the second table of commands |
| `T3: no test` from `check_model.py` | Nothing is wrong. The example has a gap for you to repair |
| `verification failed` from `practice-pki.sh` | Nothing is wrong. Checks 2 and 3 must fail |

Did you find a mistake? [Open an issue](https://github.com/aiengineeringinsider/cybersecurity-ai-security/issues) with the command, the first error message, and your Python version.

## Use it safely

- Practice only on systems, accounts, and data that you own, or that you have written permission to test.
- Keep the lab machines away from your home and work networks.
- Tidewell Goods is an invented company. All people, addresses, and events are invented, and the data contains no malware.

## The book

You can use the programs without the book. The book explains how each attack works, how to stop it, how to do each lab step by step, and how to say it in an interview.

- 391 pages and 26 chapters, from networks to AI agent security, with a topic map
- 219 interview questions with answers, and 30 of them are full system designs
- Guides for 23 labs, and the full solution of the Tidewell case
- It teaches defense. It is not a penetration testing course

**[Get the book](https://shop.beacons.ai/aiengineeringinsider/1870f7c6-db14-49f7-85ac-30ad98c3419b)** · [Newsletter](https://aiengineeringinsider.substack.com/subscribe) · [All links](https://beacons.ai/aiengineeringinsider)

This is an independent project. The companies and projects named here did not write or approve it.
