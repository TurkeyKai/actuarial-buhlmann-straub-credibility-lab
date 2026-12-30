# Actuarial Bühlmann-Straub Credibility Pricing Lab

[![CI](https://github.com/TurkeyKai/actuarial-buhlmann-straub-credibility-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/actuarial-buhlmann-straub-credibility-lab/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Empirical Bayes Experience Rating for P&C & Group Health (CAS MAS-II / SOA / UofT ACT349) (EN + 中文详解)**  
> Pure-Python nonparametric **Bühlmann-Straub Credibility** estimator solving within-group Expected Process Variance ($\hat{v}$), between-group Variance of Hypothetical Means ($\hat{a}$), $k = \hat{v}/\hat{a}$, and exposure-weighted credibility weights $Z_i = P_i / (P_i + k)$, plus Classical Limited Fluctuation full-credibility standards ($n_F = (z/k)^2(1+\text{CV}_S^2)$).  
> 非参数经验贝叶斯 Bühlmann-Straub 信度定价实验室：精准计算组内方差 $\hat{v}$、组间方差 $\hat{a}$、信度系数 $Z_i$ 与续保纯保费收缩结果，帮助新手彻底掌握北美精算经典信度理论。

---

## 1. Quick Start | 快速开始

```bash
PYTHONPATH=src python3 -m credibility_lab --report docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
