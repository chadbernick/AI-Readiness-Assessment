- Scale: **L0--L4 with behavior-based anchors (0=Not evident, 1=Novice,
  2=Practitioner, 3=Advanced, 4=Org standard-setter).**

- Inputs: **self-assessment, manager 180°, portfolio/code review,
  practical exams, short quizzes, telemetry.**

- Artifacts: **link every score to evidence (PRs, notebooks, dashboards,
  SOPs, templates, eval reports).**

- Roll-ups: **per-role heatmaps + an** Org AI Readiness Score (OARS)
  **(weighted) + top gap list.**

Default weights (tune to taste):

- Builders 45% \| Managers 25% \| Business users 30%

- Within each role, categories weighted below (can rebalance by org
  goals).

**Builders' rubric (engineers, data, ML/MLOps, applied research)**

  -----------------------------------------------------------------------------------------------------------------
  **Category**      **Weight**   **L0**          **L2 Practitioner**    **L4 Org standard-setter**  **Evidence
                                                                                                    (examples)**
  ----------------- ------------ --------------- ---------------------- --------------------------- ---------------
  **AI Fundamentals 7%           Knows terms; no Chooses eval metrics;  Designs eval taxonomies     Eval PRs, CI
  & Evals**                      evals           builds offline test    (quality, safety, cost,     gates,
                                                 sets; reports          latency); automates evals   dashboards
                                                 precision/recall +     in CI; org playbooks        
                                                 quality/harm                                       

  **RAG System      7%           Uses turnkey QA Chooses                Corpus strategy;            Retrieval
  Design**                       bot             chunking/embeddings;   freshness/grounding         configs,
                                                 hybrid search;         monitors; anti-leak         hallucination
                                                 citation fidelity      mitigation; golden-set      rate, grounding
                                                 \>85%                  coverage                    dashboards

  **Modeling &      6%           Calls API       Tunes prompts; light   Multi-model routing;        Prompt
  Tuning**                       defaults        fine-tune or adapters; distillation; safety +      libraries,
                                                 reason about           quality co-optimization     fine-tune cards
                                                 trade-offs                                         

  **Data            7%           Ad-hoc files    Data contracts;        Cross-domain contracts;     Data quality
  Engineering &                                  lineage; quality SLAs  drift & entropy monitoring; reports,
  Quality**                                      for AI                 backfills at scale          lineage graphs

  **MLOps /         8%           Manual deploys  Model registry;        Fleet mgmt; policy-as-code; Registries,
  LLMOps**                                       canary/shadow;         runtime evals; SLOs for     deploy
                                                 rollback               cost/latency                pipelines, SLOs

  **Security,       8%           Policy-aware    Secrets hygiene, PII   Threat modeling specific to Security
  Privacy, Safety**              only            minimization; red-team LLM/RAG; automated          reviews,
                                                 checklists             jailbreak suites;           red-team runs
                                                                        vendor/data DPIA inputs     

  **App Integration 6%           Demo-only       Robust error taxonomy; Explainability/citations;   UX specs, AB
  & UX**                                         retries/timeouts;      user controls; AB tests;    results, logs
                                                 basic guardrails in UX observability hooks         

  **Cost/Latency    6%           Ignores costs   Caching, batching;     Token/compute budgets per   Cost
  Engineering**                                  latency P95 tracking   feature; cost regression    dashboards,
                                                                        tests; perf SLAs            budgets

  **Product         5%           Feature-first   Problem framing;       Designs experiments; ties   PRDs,
  Thinking & ROI**                               measurable outcomes    metrics to                  experiment
                                                                        revenue/satisfaction;       plans
                                                                        kill-criteria               

  **Documentation & 5%           Siloed code     Reusable templates;    Org patterns/SDKs; internal Template repos,
  Reuse**                                        READMEs; runbooks      package releases            SDK docs
  -----------------------------------------------------------------------------------------------------------------

**Builder pass thresholds:** average ≥2.8, no category \<2 in
Security/Privacy, MLOps, or Data Quality.

**Business users rubric (analysts, sales/CS, ops, finance, marketing)**

  --------------------------------------------------------------------------------------------
  **Category**     **Weight**   **L0**    **L2 Practitioner**  **L4             **Evidence**
                                                               Multiplier**     
  ---------------- ------------ --------- -------------------- ---------------- --------------
  **AI Literacy &  8%           Unsure;   Applies data         Coaches others;  Quiz, incident
  Safe Use**                    risky     minimization; tool   flags risky use; log
                                pastes    scope understood     zero incidents   

  **Workflow       7%           One-off   3--5 repeatable      Automates        Task logs,
  Integration**                 chats     tasks/week; saves    multi-step flows templates
                                          templates            with approvals   

  **Prompting &    6%           Vague     Uses PAIR (Purpose,  Designs team     Artifacts +
  Verification**                asks      Audience, Inputs,    checklists; peer checklists
                                          Rules); verification reviews          
                                          checklist                             

  **Impact on      6%           No change 20--30% time saved   40%+ time saved; Before/after
  Output**                                on routine tasks;    measurable       samples
                                          fewer errors         quality          
                                                               lift/CSAT        

  **Data Hygiene** 5%           Messy     Uses structured      Pushes upstream  Input examples
                                inputs    inputs; redacts PII  data cleanup;    
                                                               requests         
                                                               contracts        

  **Template       4%           None      Submits role         Maintains team   Template repo
  Sharing**                               templates            library;         
                                                               versions         
                                                               templates        
  --------------------------------------------------------------------------------------------

**Business pass thresholds:** average ≥2.6, no Safety category \<2.

**Managers rubric (Eng/Product/Data/Sec leaders, enablement, shared
services)**

  ------------------------------------------------------------------------------------------------
  **Category**       **Weight**   **L0**       **L2             **L4 Org            **Evidence**
                                               Practitioner**   standard-setter**   
  ------------------ ------------ ------------ ---------------- ------------------- --------------
  **Portfolio        7%           Ad-hoc       ROI, risk,       Roadmap gates;      Roadmap docs
  Prioritization**                             feasibility      balanced bets;      
                                               triage; value    sunset policy       
                                               hypotheses                           

  **Talent Strategy  7%           Undefined    Gap heatmaps;    Succession paths;   Heatmaps,
  (Hire vs                                     cohort plans     internal guilds;    plans
  Upskill)**                                                    clear ladders       

  **Governance &     8%           Policy       Enforces gates   Metrics-driven      Approval logs
  Risk**                          slideware    (evals, DPIA,    exception mgmt;     
                                               red-team,        audit-ready trails  
                                               rollback)                            

  **Operating        6%           Sporadic     Weekly reviews;  Quarterly business  Agenda + KPI
  Rhythm**                                     incident + tech  reviews with AI     decks
                                               debt backlog     KPIs; learning OKRs 

  **Vendor & Model   6%           One-vendor   Comparative      Multi-model         Pilot reports
  Strategy**                      default      pilots; TCO      routing; exit       
                                               tracked          plans; data escrow  

  **Enablement &     5%           Ad-hoc       Role curricula;  Pattern libraries;  Training
  Knowledge**                     trainings    office hours;    certification paths calendars
                                               show-and-tell                        

  **Budget, Cost &   6%           Overruns     Budgets per      Cost/perf SLOs;     Dashboards
  Perf**                                       product; cost    regression gates    
                                               observability                        

  **Outcome          6%           Activity     Product outcomes Org-level OKRs;     OKRs;
  Ownership**                     focus        (adoption,       celebrates kill     post-mortems
                                               revenue, margin) decisions           
  ------------------------------------------------------------------------------------------------

**Manager pass thresholds:** average ≥2.8, governance ≥3.0.

**Cross-cutting maturity tracks (apply to everyone, inform OARS)**

  ---------------------------------------------------------------------------
  **Track**      **What "good" looks like    **Org metrics to watch**
                 (L3--L4)**                  
  -------------- --------------------------- --------------------------------
  **Data         Contracts across key        \% data with contracts;
  Maturity**     domains; lineage & drift    freshness SLA attainment; \#
                 monitors; RAG-ready corpora golden sets

  **Evaluation   Golden datasets per         \% features with evals; eval run
  Culture**      product; evals in CI &      frequency; quality/safety
                 runtime                     regressions caught pre-prod

  **Security &   Policy-as-code gates;       Incidents; % releases passing
  Privacy**      automated red-teaming; DPIA gates; time-to-fix
                 coverage                    

  **Reuse &      Shared prompt patterns, RAG \# templates/SDKs; reuse rate;
  Templates**    blueprints, SDKs; template  defect rate in templated
                 adoption                    features

  **Cost &       Budgets per feature; perf   \$/1k requests; cache/batch hit
  Latency**      SLOs; regression tests      rate; P95 latency

  **Change       Cohorts, clinics,           Participation; badge levels B2+;
  Enablement**   champions; monthly          internal NPS of enablement
                 knowledge demos             
  ---------------------------------------------------------------------------
