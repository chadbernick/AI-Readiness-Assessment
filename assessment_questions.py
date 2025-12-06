"""
Assessment Question Bank
Wizard-based questions for calculating L0-L4 scores automatically
"""

# Question scoring:
# Each question has options that map to points
# Total points for a category are averaged and mapped to L0-L4 scale

BUILDER_QUESTIONS = {
    'AI Fundamentals & Evals': [
        {
            'question': 'How do you currently evaluate the quality of your AI outputs?',
            'options': [
                {'text': 'I don\'t evaluate quality systematically', 'points': 0},
                {'text': 'Manual spot checks when issues are reported', 'points': 1},
                {'text': 'I have offline test sets and track precision/recall metrics', 'points': 2},
                {'text': 'Automated evals run in test environments with systematic tracking', 'points': 3},
                {'text': 'Comprehensive eval taxonomies in CI/CD with org-wide playbooks', 'points': 4}
            ]
        },
        {
            'question': 'What types of evaluation metrics do you track?',
            'options': [
                {'text': 'No metrics tracked', 'points': 0},
                {'text': 'Basic accuracy only', 'points': 1},
                {'text': 'Quality, harm detection, and basic performance metrics', 'points': 2},
                {'text': 'Multiple metric types including safety and cost', 'points': 3},
                {'text': 'Full taxonomy: quality, safety, cost, latency with automated dashboards', 'points': 4}
            ]
        },
        {
            'question': 'How automated is your evaluation process?',
            'options': [
                {'text': 'Completely manual', 'points': 0},
                {'text': 'Some scripts but mostly manual', 'points': 1},
                {'text': 'Semi-automated with regular manual reviews', 'points': 2},
                {'text': 'Mostly automated with CI integration', 'points': 3},
                {'text': 'Fully automated in CI/CD with quality gates', 'points': 4}
            ]
        }
    ],
    'RAG System Design': [
        {
            'question': 'What is your current RAG implementation approach?',
            'options': [
                {'text': 'Using a turnkey QA chatbot solution', 'points': 0},
                {'text': 'Basic RAG with default settings', 'points': 1},
                {'text': 'Custom chunking/embeddings with hybrid search', 'points': 2},
                {'text': 'Optimized retrieval with quality monitoring', 'points': 3},
                {'text': 'Full corpus strategy with freshness monitors and anti-leak mitigation', 'points': 4}
            ]
        },
        {
            'question': 'How do you measure and ensure citation fidelity?',
            'options': [
                {'text': 'No citation tracking', 'points': 0},
                {'text': 'Occasional manual verification', 'points': 1},
                {'text': 'Tracking citation fidelity >85%', 'points': 2},
                {'text': 'Automated citation tracking with alerts', 'points': 3},
                {'text': 'Golden-set coverage with grounding dashboards', 'points': 4}
            ]
        },
        {
            'question': 'What is your strategy for keeping RAG data fresh and relevant?',
            'options': [
                {'text': 'Data is static/rarely updated', 'points': 0},
                {'text': 'Manual updates on request', 'points': 1},
                {'text': 'Scheduled batch updates', 'points': 2},
                {'text': 'Automated updates with version control', 'points': 3},
                {'text': 'Real-time freshness monitoring with automated refresh policies', 'points': 4}
            ]
        }
    ],
    'Modeling & Tuning': [
        {
            'question': 'How do you approach model selection and optimization?',
            'options': [
                {'text': 'Use API defaults without customization', 'points': 0},
                {'text': 'Basic prompt engineering only', 'points': 1},
                {'text': 'Systematic prompt tuning with light fine-tuning', 'points': 2},
                {'text': 'Advanced optimization with model experimentation', 'points': 3},
                {'text': 'Multi-model routing with distillation and safety co-optimization', 'points': 4}
            ]
        },
        {
            'question': 'How do you manage prompts in your organization?',
            'options': [
                {'text': 'Ad-hoc prompts, not tracked', 'points': 0},
                {'text': 'Some prompts saved locally', 'points': 1},
                {'text': 'Prompt library with version control', 'points': 2},
                {'text': 'Centralized prompt management with testing', 'points': 3},
                {'text': 'Enterprise prompt library with automated A/B testing', 'points': 4}
            ]
        }
    ],
    'Data Engineering & Quality': [
        {
            'question': 'How do you manage data for AI applications?',
            'options': [
                {'text': 'Ad-hoc files without structure', 'points': 0},
                {'text': 'Basic file organization', 'points': 1},
                {'text': 'Data contracts with lineage and quality SLAs', 'points': 2},
                {'text': 'Automated quality monitoring and validation', 'points': 3},
                {'text': 'Cross-domain contracts with drift detection and backfills at scale', 'points': 4}
            ]
        },
        {
            'question': 'How do you ensure data quality for AI/ML?',
            'options': [
                {'text': 'No quality checks', 'points': 0},
                {'text': 'Manual spot checks', 'points': 1},
                {'text': 'Automated data validation rules', 'points': 2},
                {'text': 'Comprehensive quality dashboards', 'points': 3},
                {'text': 'Entropy monitoring with automated remediation', 'points': 4}
            ]
        }
    ],
    'MLOps / LLMOps': [
        {
            'question': 'How do you deploy AI/ML models?',
            'options': [
                {'text': 'Manual deployments', 'points': 0},
                {'text': 'Basic scripted deployment', 'points': 1},
                {'text': 'Model registry with canary/shadow deployments', 'points': 2},
                {'text': 'Automated pipelines with monitoring', 'points': 3},
                {'text': 'Fleet management with policy-as-code and runtime evals', 'points': 4}
            ]
        },
        {
            'question': 'What deployment patterns do you use?',
            'options': [
                {'text': 'Direct production deployment', 'points': 0},
                {'text': 'Basic blue-green deployment', 'points': 1},
                {'text': 'Canary releases with rollback capability', 'points': 2},
                {'text': 'Progressive rollouts with monitoring', 'points': 3},
                {'text': 'Multi-stage with SLOs for cost/latency', 'points': 4}
            ]
        }
    ],
    'Security, Privacy, Safety': [
        {
            'question': 'What security practices do you follow for AI systems?',
            'options': [
                {'text': 'General awareness only', 'points': 0},
                {'text': 'Basic security hygiene', 'points': 1},
                {'text': 'Secrets hygiene, PII minimization, red-team checklists', 'points': 2},
                {'text': 'Automated security scanning', 'points': 3},
                {'text': 'LLM-specific threat modeling with automated jailbreak suites', 'points': 4}
            ]
        },
        {
            'question': 'How do you handle sensitive data in AI systems?',
            'options': [
                {'text': 'No special handling', 'points': 0},
                {'text': 'Basic awareness of sensitive data', 'points': 1},
                {'text': 'PII detection and redaction', 'points': 2},
                {'text': 'Automated data classification and protection', 'points': 3},
                {'text': 'Comprehensive DPIA with vendor data escrow', 'points': 4}
            ]
        }
    ],
    'App Integration & UX': [
        {
            'question': 'What is your AI application maturity level?',
            'options': [
                {'text': 'Demo or prototype only', 'points': 0},
                {'text': 'Basic integration in production', 'points': 1},
                {'text': 'Robust error handling with retries and guardrails', 'points': 2},
                {'text': 'Production-ready with user feedback loops', 'points': 3},
                {'text': 'Full explainability, user controls, A/B testing, observability', 'points': 4}
            ]
        },
        {
            'question': 'How do you handle errors and edge cases?',
            'options': [
                {'text': 'Minimal error handling', 'points': 0},
                {'text': 'Basic try-catch blocks', 'points': 1},
                {'text': 'Comprehensive error taxonomy with retries', 'points': 2},
                {'text': 'User-friendly error messages with recovery options', 'points': 3},
                {'text': 'Observability hooks with automated incident response', 'points': 4}
            ]
        }
    ],
    'Cost/Latency Engineering': [
        {
            'question': 'How do you manage AI infrastructure costs?',
            'options': [
                {'text': 'Not tracking costs', 'points': 0},
                {'text': 'Basic awareness of spending', 'points': 1},
                {'text': 'Caching and batching with P95 latency tracking', 'points': 2},
                {'text': 'Cost dashboards with optimization strategies', 'points': 3},
                {'text': 'Token budgets per feature with cost regression tests', 'points': 4}
            ]
        },
        {
            'question': 'What performance optimization techniques do you use?',
            'options': [
                {'text': 'No optimization', 'points': 0},
                {'text': 'Basic caching', 'points': 1},
                {'text': 'Caching and request batching', 'points': 2},
                {'text': 'Multi-layer caching with CDN', 'points': 3},
                {'text': 'Full perf SLOs with automated regression testing', 'points': 4}
            ]
        }
    ],
    'Product Thinking & ROI': [
        {
            'question': 'How do you approach AI feature development?',
            'options': [
                {'text': 'Feature-first without business case', 'points': 0},
                {'text': 'Some consideration of business value', 'points': 1},
                {'text': 'Clear problem framing with measurable outcomes', 'points': 2},
                {'text': 'Hypothesis-driven with metrics', 'points': 3},
                {'text': 'Full experiment design tied to revenue/satisfaction with kill criteria', 'points': 4}
            ]
        },
        {
            'question': 'How do you measure AI feature success?',
            'options': [
                {'text': 'Not measured', 'points': 0},
                {'text': 'Usage metrics only', 'points': 1},
                {'text': 'User satisfaction and engagement', 'points': 2},
                {'text': 'Business impact metrics (revenue, efficiency)', 'points': 3},
                {'text': 'Full ROI analysis with A/B testing and kill criteria', 'points': 4}
            ]
        }
    ],
    'Documentation & Reuse': [
        {
            'question': 'How do you document AI work?',
            'options': [
                {'text': 'Minimal or no documentation', 'points': 0},
                {'text': 'Basic README files', 'points': 1},
                {'text': 'Reusable templates and runbooks', 'points': 2},
                {'text': 'Shared knowledge base with examples', 'points': 3},
                {'text': 'Organization patterns/SDKs with internal package releases', 'points': 4}
            ]
        },
        {
            'question': 'How is code and knowledge shared across teams?',
            'options': [
                {'text': 'Siloed, not shared', 'points': 0},
                {'text': 'Informal sharing', 'points': 1},
                {'text': 'Template repository', 'points': 2},
                {'text': 'Internal library with documentation', 'points': 3},
                {'text': 'Enterprise SDK with versioned releases', 'points': 4}
            ]
        }
    ]
}

BUSINESS_USER_QUESTIONS = {
    'AI Literacy & Safe Use': [
        {
            'question': 'How confident are you in using AI tools safely?',
            'options': [
                {'text': 'Unsure about safe practices, sometimes paste sensitive data', 'points': 0},
                {'text': 'Basic awareness, trying to be careful', 'points': 1},
                {'text': 'Apply data minimization consistently, understand tool scope', 'points': 2},
                {'text': 'Coach others on safe practices, rarely make mistakes', 'points': 3},
                {'text': 'Expert user, train others, zero incidents', 'points': 4}
            ]
        },
        {
            'question': 'How do you handle sensitive company information with AI?',
            'options': [
                {'text': 'Not careful about what I share', 'points': 0},
                {'text': 'Somewhat careful, but unsure of boundaries', 'points': 1},
                {'text': 'Actively redact PII and sensitive data', 'points': 2},
                {'text': 'Follow strict protocols, use approved tools only', 'points': 3},
                {'text': 'Set standards for team, maintain incident-free record', 'points': 4}
            ]
        }
    ],
    'Workflow Integration': [
        {
            'question': 'How often do you use AI in your daily work?',
            'options': [
                {'text': 'Rarely or one-off experiments', 'points': 0},
                {'text': '1-2 times per week', 'points': 1},
                {'text': '3-5 repeatable tasks per week with saved templates', 'points': 2},
                {'text': 'Daily use across multiple workflows', 'points': 3},
                {'text': 'Automated multi-step flows with approvals', 'points': 4}
            ]
        },
        {
            'question': 'How integrated is AI into your work processes?',
            'options': [
                {'text': 'Not integrated, ad-hoc use only', 'points': 0},
                {'text': 'Used for occasional tasks', 'points': 1},
                {'text': 'Regular use with saved templates', 'points': 2},
                {'text': 'Core part of daily workflow', 'points': 3},
                {'text': 'Fully automated workflows with AI at multiple steps', 'points': 4}
            ]
        }
    ],
    'Prompting & Verification': [
        {
            'question': 'How do you write prompts for AI tools?',
            'options': [
                {'text': 'Vague or unclear instructions', 'points': 0},
                {'text': 'Getting clearer with practice', 'points': 1},
                {'text': 'Use PAIR framework (Purpose, Audience, Inputs, Rules)', 'points': 2},
                {'text': 'Structured prompts with verification checklists', 'points': 3},
                {'text': 'Design team checklists, conduct peer reviews', 'points': 4}
            ]
        },
        {
            'question': 'How do you verify AI-generated outputs?',
            'options': [
                {'text': 'Rarely verify, trust the output', 'points': 0},
                {'text': 'Quick glance for obvious errors', 'points': 1},
                {'text': 'Use verification checklist consistently', 'points': 2},
                {'text': 'Systematic verification with documented process', 'points': 3},
                {'text': 'Multi-step verification with peer review', 'points': 4}
            ]
        }
    ],
    'Impact on Output': [
        {
            'question': 'How has AI impacted your productivity?',
            'options': [
                {'text': 'No measurable change', 'points': 0},
                {'text': '~10% time saved on some tasks', 'points': 1},
                {'text': '20-30% time saved on routine tasks with fewer errors', 'points': 2},
                {'text': '30-40% productivity improvement', 'points': 3},
                {'text': '40%+ time saved with measurable quality lift', 'points': 4}
            ]
        },
        {
            'question': 'How has AI affected the quality of your work?',
            'options': [
                {'text': 'No noticeable impact or sometimes worse', 'points': 0},
                {'text': 'Slightly better in some areas', 'points': 1},
                {'text': 'Noticeably fewer errors', 'points': 2},
                {'text': 'Consistently higher quality outputs', 'points': 3},
                {'text': 'Measurable quality improvement with customer satisfaction gains', 'points': 4}
            ]
        }
    ],
    'Data Hygiene': [
        {
            'question': 'How organized is your data for AI use?',
            'options': [
                {'text': 'Messy, unstructured inputs', 'points': 0},
                {'text': 'Somewhat organized', 'points': 1},
                {'text': 'Use structured inputs, redact PII', 'points': 2},
                {'text': 'Well-organized with consistent formatting', 'points': 3},
                {'text': 'Push for upstream data cleanup, request data contracts', 'points': 4}
            ]
        }
    ],
    'Template Sharing': [
        {
            'question': 'Do you share AI templates/prompts with your team?',
            'options': [
                {'text': 'No sharing, keep to myself', 'points': 0},
                {'text': 'Occasional informal sharing', 'points': 1},
                {'text': 'Actively submit useful templates to team', 'points': 2},
                {'text': 'Regular contributor to team library', 'points': 3},
                {'text': 'Maintain team library with versioned templates', 'points': 4}
            ]
        }
    ]
}

MANAGER_QUESTIONS = {
    'Portfolio Prioritization': [
        {
            'question': 'How do you prioritize AI initiatives?',
            'options': [
                {'text': 'Ad-hoc decisions without framework', 'points': 0},
                {'text': 'Basic prioritization by urgency', 'points': 1},
                {'text': 'Consider ROI, risk, and feasibility with value hypotheses', 'points': 2},
                {'text': 'Systematic portfolio management process', 'points': 3},
                {'text': 'Roadmap gates with balanced bets and sunset policies', 'points': 4}
            ]
        },
        {
            'question': 'How do you decide when to stop or pivot AI projects?',
            'options': [
                {'text': 'Projects continue indefinitely', 'points': 0},
                {'text': 'Stop when clearly failing', 'points': 1},
                {'text': 'Review quarterly with basic criteria', 'points': 2},
                {'text': 'Data-driven kill criteria', 'points': 3},
                {'text': 'Clear kill criteria with documented sunset policy', 'points': 4}
            ]
        }
    ],
    'Talent Strategy (Hire vs Upskill)': [
        {
            'question': 'How do you address AI skill gaps in your team?',
            'options': [
                {'text': 'No defined strategy', 'points': 0},
                {'text': 'Reactive hiring when needed', 'points': 1},
                {'text': 'Gap heatmaps with cohort training plans', 'points': 2},
                {'text': 'Proactive development program', 'points': 3},
                {'text': 'Succession paths, internal guilds, clear career ladders', 'points': 4}
            ]
        },
        {
            'question': 'What is your approach to AI talent development?',
            'options': [
                {'text': 'No formal development program', 'points': 0},
                {'text': 'Ad-hoc training opportunities', 'points': 1},
                {'text': 'Structured cohort plans', 'points': 2},
                {'text': 'Regular training with mentorship', 'points': 3},
                {'text': 'Internal guilds with certification paths', 'points': 4}
            ]
        }
    ],
    'Governance & Risk': [
        {
            'question': 'How do you govern AI deployments?',
            'options': [
                {'text': 'Policy documents exist but not enforced', 'points': 0},
                {'text': 'Basic review process', 'points': 1},
                {'text': 'Enforce gates: evals, DPIA, red-team, rollback capability', 'points': 2},
                {'text': 'Systematic governance with tracking', 'points': 3},
                {'text': 'Metrics-driven exception management with audit trails', 'points': 4}
            ]
        },
        {
            'question': 'How prepared are you for AI audits or reviews?',
            'options': [
                {'text': 'Not prepared, no documentation', 'points': 0},
                {'text': 'Some documentation exists', 'points': 1},
                {'text': 'Standard approval process documented', 'points': 2},
                {'text': 'Audit trail for major decisions', 'points': 3},
                {'text': 'Fully audit-ready with comprehensive logs', 'points': 4}
            ]
        }
    ],
    'Operating Rhythm': [
        {
            'question': 'How often do you review AI initiatives and metrics?',
            'options': [
                {'text': 'Sporadic or when problems arise', 'points': 0},
                {'text': 'Monthly informal check-ins', 'points': 1},
                {'text': 'Weekly reviews with incident and tech debt backlog', 'points': 2},
                {'text': 'Regular cadence with structured agendas', 'points': 3},
                {'text': 'Quarterly business reviews with AI KPIs and learning OKRs', 'points': 4}
            ]
        }
    ],
    'Vendor & Model Strategy': [
        {
            'question': 'How do you approach AI vendor selection?',
            'options': [
                {'text': 'Stick with one vendor by default', 'points': 0},
                {'text': 'Aware of alternatives but haven\'t evaluated', 'points': 1},
                {'text': 'Run comparative pilots, track TCO', 'points': 2},
                {'text': 'Strategic vendor evaluation process', 'points': 3},
                {'text': 'Multi-model routing with exit plans and data escrow', 'points': 4}
            ]
        },
        {
            'question': 'What is your vendor risk mitigation strategy?',
            'options': [
                {'text': 'No mitigation strategy', 'points': 0},
                {'text': 'Basic contract terms', 'points': 1},
                {'text': 'Track costs and evaluate alternatives', 'points': 2},
                {'text': 'Multiple vendor options available', 'points': 3},
                {'text': 'Exit plans ready with data escrow agreements', 'points': 4}
            ]
        }
    ],
    'Enablement & Knowledge': [
        {
            'question': 'How do you enable your team on AI capabilities?',
            'options': [
                {'text': 'Ad-hoc trainings when requested', 'points': 0},
                {'text': 'Occasional workshops', 'points': 1},
                {'text': 'Role-specific curricula with office hours', 'points': 2},
                {'text': 'Structured learning program', 'points': 3},
                {'text': 'Pattern libraries with certification paths', 'points': 4}
            ]
        }
    ],
    'Budget, Cost & Perf': [
        {
            'question': 'How do you manage AI-related costs?',
            'options': [
                {'text': 'Frequent overruns, reactive management', 'points': 0},
                {'text': 'Basic budget tracking', 'points': 1},
                {'text': 'Budgets per product with cost observability', 'points': 2},
                {'text': 'Proactive cost management with alerts', 'points': 3},
                {'text': 'Cost/perf SLOs with regression gates', 'points': 4}
            ]
        }
    ],
    'Outcome Ownership': [
        {
            'question': 'How do you measure success of AI initiatives?',
            'options': [
                {'text': 'Activity-based (features shipped)', 'points': 0},
                {'text': 'Output tracking (usage metrics)', 'points': 1},
                {'text': 'Product outcomes (adoption, revenue, margin)', 'points': 2},
                {'text': 'Business impact with clear attribution', 'points': 3},
                {'text': 'Org-level OKRs, celebrate kill decisions', 'points': 4}
            ]
        }
    ]
}

def get_questions_for_role(role_type):
    """Get question bank for a specific role"""
    if role_type == 'builder':
        return BUILDER_QUESTIONS
    elif role_type == 'business_user':
        return BUSINESS_USER_QUESTIONS
    elif role_type == 'manager':
        return MANAGER_QUESTIONS
    else:
        raise ValueError(f"Unknown role type: {role_type}")

def calculate_level_from_points(points):
    """
    Convert average points (0-4) to L0-L4 level
    Points are already on 0-4 scale from question options
    """
    if points < 0.5:
        return 0
    elif points < 1.5:
        return 1
    elif points < 2.5:
        return 2
    elif points < 3.5:
        return 3
    else:
        return 4

def calculate_category_score(answers):
    """
    Calculate category score from question answers
    answers: list of selected point values
    returns: L0-L4 level
    """
    if not answers:
        return 0

    avg_points = sum(answers) / len(answers)
    return calculate_level_from_points(avg_points)

def get_level_description(level):
    """Get human-readable description for a level"""
    descriptions = {
        0: 'L0: Not evident',
        1: 'L1: Novice',
        2: 'L2: Practitioner',
        3: 'L3: Advanced',
        4: 'L4: Organization standard-setter'
    }
    return descriptions.get(level, 'Unknown')
