# ad-account-lockout-analyzer

Analyse Active Directory account lockouts from a CSV: users with 3 or more lockouts are repeat offenders, with lockouts per user and per workstation and the total failed logon attempts, so a brute-force target or a broken saved password stands out.

Sample input is included (sample-lockouts.csv).

## How to run

```sh
python3 main.py sample-lockouts.csv
```

## Example output

```
Account lockout analysis: 8 lockouts, 5 users, 40 failed attempts
Repeat offenders (3 or more lockouts):
  ali.ahmed: 3 lockouts, 15 failed attempts, workstations: WS-014
Lockouts per user:
  ali.ahmed: 3
  sara.khan: 2
  bilal.hussain: 1
  hina.raza: 1
  usman.tariq: 1
Lockouts per workstation:
  WS-014: 3
  WS-021: 2
  WS-007: 1
  WS-009: 1
  WS-033: 1
```

Standard library only. Run the tests with `python3 -m unittest discover`.
