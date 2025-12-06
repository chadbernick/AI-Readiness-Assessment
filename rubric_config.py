"""
Rubric Configuration - Defines all assessment categories, weights, and level descriptions
Based on the provided rubric examples
"""

# Overall dimension weights for OARS calculation
DIMENSION_WEIGHTS = {
    'builder': 0.45,
    'business_user': 0.30,
    'manager': 0.25
}

# Builders Rubric
BUILDER_CATEGORIES = {
    'AI Fundamentals & Evals': {
        'weight': 0.07,
        'levels': {
            0: 'Knows terms; no evals',
            1: 'Basic understanding; manual testing',
            2: 'Chooses eval metrics; builds offline test sets; reports precision/recall + quality/harm',
            3: 'Automated evals in test environments; systematic quality tracking',
            4: 'Designs eval taxonomies (quality, safety, cost, latency); automates evals in CI; org playbooks'
        },
        'evidence_examples': 'Eval PRs, CI gates, dashboards'
    },
    'RAG System Design': {
        'weight': 0.07,
        'levels': {
            0: 'Uses turnkey QA bot',
            1: 'Understands basic RAG concepts',
            2: 'Chooses chunking/embeddings; hybrid search; citation fidelity >85%',
            3: 'Optimizes retrieval quality; monitors grounding metrics',
            4: 'Corpus strategy; freshness/grounding monitors; anti-leak mitigation; golden-set coverage'
        },
        'evidence_examples': 'Retrieval configs, hallucination rate, grounding dashboards'
    },
    'Modeling & Tuning': {
        'weight': 0.06,
        'levels': {
            0: 'Calls API defaults',
            1: 'Basic prompt engineering',
            2: 'Tunes prompts; light fine-tune or adapters; reason about trade-offs',
            3: 'Systematic prompt optimization; model selection expertise',
            4: 'Multi-model routing; distillation; safety + quality co-optimization'
        },
        'evidence_examples': 'Prompt libraries, fine-tune cards'
    },
    'Data Engineering & Quality': {
        'weight': 0.07,
        'levels': {
            0: 'Ad-hoc files',
            1: 'Basic data pipelines',
            2: 'Data contracts; lineage; quality SLAs for AI',
            3: 'Automated quality monitoring; data versioning',
            4: 'Cross-domain contracts; drift & entropy monitoring; backfills at scale'
        },
        'evidence_examples': 'Data quality reports, lineage graphs'
    },
    'MLOps / LLMOps': {
        'weight': 0.08,
        'levels': {
            0: 'Manual deploys',
            1: 'Basic CI/CD',
            2: 'Model registry; canary/shadow; rollback',
            3: 'Automated deployment pipelines; monitoring',
            4: 'Fleet mgmt; policy-as-code; runtime evals; SLOs for cost/latency'
        },
        'evidence_examples': 'Registries, deploy pipelines, SLOs'
    },
    'Security, Privacy, Safety': {
        'weight': 0.08,
        'levels': {
            0: 'Policy-aware only',
            1: 'Basic security hygiene',
            2: 'Secrets hygiene, PII minimization; red-team checklists',
            3: 'Automated security scanning; systematic threat analysis',
            4: 'Threat modeling specific to LLM/RAG; automated jailbreak suites; vendor/data DPIA inputs'
        },
        'evidence_examples': 'Security reviews, red-team runs'
    },
    'App Integration & UX': {
        'weight': 0.06,
        'levels': {
            0: 'Demo-only',
            1: 'Basic integration',
            2: 'Robust error taxonomy; retries/timeouts; basic guardrails in UX',
            3: 'Production-ready UX; user feedback loops',
            4: 'Explainability/citations; user controls; AB tests; observability hooks'
        },
        'evidence_examples': 'UX specs, AB results, logs'
    },
    'Cost/Latency Engineering': {
        'weight': 0.06,
        'levels': {
            0: 'Ignores costs',
            1: 'Basic cost awareness',
            2: 'Caching, batching; latency P95 tracking',
            3: 'Cost optimization strategies; performance monitoring',
            4: 'Token/compute budgets per feature; cost regression tests; perf SLAs'
        },
        'evidence_examples': 'Cost dashboards, budgets'
    },
    'Product Thinking & ROI': {
        'weight': 0.05,
        'levels': {
            0: 'Feature-first',
            1: 'Basic problem awareness',
            2: 'Problem framing; measurable outcomes',
            3: 'Experiment-driven development',
            4: 'Designs experiments; ties metrics to revenue/satisfaction; kill-criteria'
        },
        'evidence_examples': 'PRDs, experiment plans'
    },
    'Documentation & Reuse': {
        'weight': 0.05,
        'levels': {
            0: 'Siloed code',
            1: 'Basic documentation',
            2: 'Reusable templates; READMEs; runbooks',
            3: 'Shared knowledge base',
            4: 'Org patterns/SDKs; internal package releases'
        },
        'evidence_examples': 'Template repos, SDK docs'
    }
}

# Business Users Rubric
BUSINESS_USER_CATEGORIES = {
    'AI Literacy & Safe Use': {
        'weight': 0.08,
        'levels': {
            0: 'Unsure; risky pastes',
            1: 'Basic awareness; occasional safe use',
            2: 'Applies data minimization; tool scope understood',
            3: 'Consistent safe practices; mentors others occasionally',
            4: 'Coaches others; flags risky use; zero incidents'
        },
        'evidence_examples': 'Quiz, incident log'
    },
    'Workflow Integration': {
        'weight': 0.07,
        'levels': {
            0: 'One-off chats',
            1: 'Occasional AI-assisted tasks',
            2: '3-5 repeatable tasks/week; saves templates',
            3: 'Daily workflow integration',
            4: 'Automates multi-step flows with approvals'
        },
        'evidence_examples': 'Task logs, templates'
    },
    'Prompting & Verification': {
        'weight': 0.06,
        'levels': {
            0: 'Vague asks',
            1: 'Basic prompting',
            2: 'Uses PAIR (Purpose, Audience, Inputs, Rules); verification checklist',
            3: 'Advanced prompting techniques',
            4: 'Designs team checklists; peer reviews'
        },
        'evidence_examples': 'Artifacts + checklists'
    },
    'Impact on Output': {
        'weight': 0.06,
        'levels': {
            0: 'No change',
            1: '10% efficiency gain',
            2: '20-30% time saved on routine tasks; fewer errors',
            3: '30-40% productivity improvement',
            4: '40%+ time saved; measurable quality lift/CSAT'
        },
        'evidence_examples': 'Before/after samples'
    },
    'Data Hygiene': {
        'weight': 0.05,
        'levels': {
            0: 'Messy inputs',
            1: 'Occasional cleanup',
            2: 'Uses structured inputs; redacts PII',
            3: 'Systematic data preparation',
            4: 'Pushes upstream data cleanup; requests contracts'
        },
        'evidence_examples': 'Input examples'
    },
    'Template Sharing': {
        'weight': 0.04,
        'levels': {
            0: 'None',
            1: 'Occasional sharing',
            2: 'Submits role templates',
            3: 'Regular contributions',
            4: 'Maintains team library; versions templates'
        },
        'evidence_examples': 'Template repo'
    }
}

# Managers Rubric
MANAGER_CATEGORIES = {
    'Portfolio Prioritization': {
        'weight': 0.07,
        'levels': {
            0: 'Ad-hoc',
            1: 'Basic prioritization',
            2: 'ROI, risk, feasibility triage; value hypotheses',
            3: 'Systematic portfolio management',
            4: 'Roadmap gates; balanced bets; sunset policy'
        },
        'evidence_examples': 'Roadmap docs'
    },
    'Talent Strategy (Hire vs Upskill)': {
        'weight': 0.07,
        'levels': {
            0: 'Undefined',
            1: 'Reactive hiring',
            2: 'Gap heatmaps; cohort plans',
            3: 'Proactive talent development',
            4: 'Succession paths; internal guilds; clear ladders'
        },
        'evidence_examples': 'Heatmaps, plans'
    },
    'Governance & Risk': {
        'weight': 0.08,
        'levels': {
            0: 'Policy slideware',
            1: 'Basic policies in place',
            2: 'Enforces gates (evals, DPIA, red-team, rollback)',
            3: 'Systematic risk management',
            4: 'Metrics-driven exception mgmt; audit-ready trails'
        },
        'evidence_examples': 'Approval logs'
    },
    'Operating Rhythm': {
        'weight': 0.06,
        'levels': {
            0: 'Sporadic',
            1: 'Monthly check-ins',
            2: 'Weekly reviews; incident + tech debt backlog',
            3: 'Consistent operational cadence',
            4: 'Quarterly business reviews with AI KPIs; learning OKRs'
        },
        'evidence_examples': 'Agenda + KPI decks'
    },
    'Vendor & Model Strategy': {
        'weight': 0.06,
        'levels': {
            0: 'One-vendor default',
            1: 'Aware of alternatives',
            2: 'Comparative pilots; TCO tracked',
            3: 'Strategic vendor management',
            4: 'Multi-model routing; exit plans; data escrow'
        },
        'evidence_examples': 'Pilot reports'
    },
    'Enablement & Knowledge': {
        'weight': 0.05,
        'levels': {
            0: 'Ad-hoc trainings',
            1: 'Occasional workshops',
            2: 'Role curricula; office hours; show-and-tell',
            3: 'Structured learning programs',
            4: 'Pattern libraries; certification paths'
        },
        'evidence_examples': 'Training calendars'
    },
    'Budget, Cost & Perf': {
        'weight': 0.06,
        'levels': {
            0: 'Overruns',
            1: 'Basic budget tracking',
            2: 'Budgets per product; cost observability',
            3: 'Proactive cost management',
            4: 'Cost/perf SLOs; regression gates'
        },
        'evidence_examples': 'Dashboards'
    },
    'Outcome Ownership': {
        'weight': 0.06,
        'levels': {
            0: 'Activity focus',
            1: 'Output tracking',
            2: 'Product outcomes (adoption, revenue, margin)',
            3: 'Business impact orientation',
            4: 'Org-level OKRs; celebrates kill decisions'
        },
        'evidence_examples': 'OKRs; post-mortems'
    }
}

# Pass thresholds
PASS_THRESHOLDS = {
    'builder': {
        'average': 2.8,
        'critical_categories': {
            'Security, Privacy, Safety': 2.0,
            'MLOps / LLMOps': 2.0,
            'Data Engineering & Quality': 2.0
        }
    },
    'business_user': {
        'average': 2.6,
        'critical_categories': {
            'AI Literacy & Safe Use': 2.0
        }
    },
    'manager': {
        'average': 2.8,
        'critical_categories': {
            'Governance & Risk': 3.0
        }
    }
}

def get_rubric(role_type):
    """Get the appropriate rubric for a given role type"""
    if role_type == 'builder':
        return BUILDER_CATEGORIES
    elif role_type == 'business_user':
        return BUSINESS_USER_CATEGORIES
    elif role_type == 'manager':
        return MANAGER_CATEGORIES
    else:
        raise ValueError(f"Unknown role type: {role_type}")

def calculate_weighted_average(scores_dict, rubric):
    """
    Calculate weighted average for a set of category scores
    scores_dict: {category_name: score_value}
    rubric: category configuration with weights
    """
    total_weight = 0
    weighted_sum = 0

    for category, score in scores_dict.items():
        if category in rubric:
            weight = rubric[category]['weight']
            weighted_sum += score * weight
            total_weight += weight

    if total_weight == 0:
        return 0

    return weighted_sum / total_weight

def check_pass_criteria(role_type, category_scores):
    """
    Check if scores meet pass thresholds
    Returns (passed: bool, failures: list of reasons)
    """
    threshold_config = PASS_THRESHOLDS.get(role_type, {})
    rubric = get_rubric(role_type)
    failures = []

    # Check average
    avg_score = calculate_weighted_average(category_scores, rubric)
    required_avg = threshold_config.get('average', 0)

    if avg_score < required_avg:
        failures.append(f"Average score {avg_score:.2f} below required {required_avg}")

    # Check critical categories
    critical = threshold_config.get('critical_categories', {})
    for category, min_score in critical.items():
        actual_score = category_scores.get(category, 0)
        if actual_score < min_score:
            failures.append(f"{category} score {actual_score} below required {min_score}")

    return len(failures) == 0, failures
