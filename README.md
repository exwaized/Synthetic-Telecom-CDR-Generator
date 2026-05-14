# Synthetic-Telecom-CDR-Generator
Generate realistic telecom call records with 5 user profiles (business, heavy_user, low_usage, roamer, data_lover), temporal patterns, and geographic distribution. Perfect for churn prediction, network optimization, and training GenAI agents without privacy concerns.

# 📱 Synthetic Telecom CDR Generator

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## 🎯 What Problem Does This Solve?

Telecom companies face THREE major barriers to AI/ML innovation:

| Barrier | How This Project Solves It |
|---------|---------------------------|
| **🔒 Data Privacy** | Real customer data can't be shared. This generates synthetic data with identical statistical properties but zero PII. |
| **⏰ Data Access** | Getting real data takes weeks of legal approval. This gives instant data in 30 seconds. |
| **📊 Benchmarking** | No standard dataset exists. This creates reproducible benchmarks for comparing models. |

## ✨ Key Features

- **🚀 High Performance**: Generate 30,000+ CDR records in 30 seconds
- **👥 5 Realistic User Profiles**: Business, Heavy User, Low Usage, Roamer, Data Lover
- **🕒 Temporal Patterns**: Morning/evening peaks, weekend vs weekday behavior
- **📍 Geographic Distribution**: 10 Indian cities with 5 cell towers each
- **🔒 Privacy First**: No real PII, hashed identifiers, differential privacy ready
- **📊 Built-in Validation**: Quality scoring, distribution checks, anomaly detection
- **🎨 Interactive Dashboard**: Plotly visualizations for data exploration
- **🐳 Production Ready**: Docker support, CI/CD pipeline, 85%+ test coverage

## 📊 Generated Data Schema

| Column | Type | Description |
|--------|------|-------------|
| `cdr_id` | string | Unique record identifier |
| `subscriber_id` | string | Hashed subscriber identifier |
| `timestamp` | datetime | Call/SMS/data session time |
| `call_duration_sec` | int | Duration in seconds (0 for SMS/data) |
| `call_type` | string | MOBILE_ORIG, MOBILE_TERM, SMS, DATA_SESSION, INTERNATIONAL, ROAMING |
| `tower_id` | string | Cell tower identifier |
| `city` | string | City name (Mumbai, Delhi, etc.) |
| `data_usage_mb` | float | Data consumed in MB |
| `profile_type` | string | User behavior profile |
| `plan_type` | string | prepaid/postpaid |
| `tenure_days` | float | Customer lifetime in days |

## 🎯 Complete Use Cases for Synthetic Telecom CDR Data

1. Churn Prediction - Identify customers likely to leave before they cancel their subscription
2. Network Congestion - Find overloaded cell towers and optimize traffic distribution
3. GenAI Agent Training - Generate realistic incident data to train LLM agents for network analysis
4. Customer Segmentation - Group users by behavior patterns for targeted marketing
5. Pricing Optimization - Design optimal plan tiers based on actual usage patterns
6. Fraud Detection - Spot unusual calling patterns indicating SIM box fraud or toll fraud
7. Workforce Planning - Forecast call volumes to optimize call center staffing
8. Enterprise Retention - Identify high-value business customers at risk of leaving
9. Coverage Gaps - Find geographic areas with poor network coverage or high roaming
10. ML Benchmarking - Compare different algorithms on a standard, reproducible dataset

## 🚀 Quick Start

### Google Colab 
