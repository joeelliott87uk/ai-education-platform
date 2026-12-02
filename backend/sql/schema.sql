CREATE TABLE IF NOT EXISTS projects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    local_path VARCHAR(1024),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS plans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    project_id INT NOT NULL,
    version INT NOT NULL DEFAULT 1,
    content LONGTEXT NOT NULL,
    status ENUM(
        'draft',
        'active',
        'archived'
    ) DEFAULT 'draft' NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    active_project_id INT GENERATED ALWAYS AS (
        CASE
            WHEN status = 'active' THEN project_id
            ELSE NULL
        END
    ) STORED,

    UNIQUE (project_id, version),
    UNIQUE (active_project_id),

    FOREIGN KEY (project_id)
        REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS stages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    plan_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    position INT NOT NULL,
    completion_criteria TEXT,
    status ENUM(
        'pending',
        'in_progress',
        'awaiting_approval',
        'paused',
        'completed',
        'blocked'
    ) DEFAULT 'pending' NOT NULL,

    UNIQUE (plan_id, position),

    FOREIGN KEY (plan_id)
        REFERENCES plans(id)
);

CREATE TABLE IF NOT EXISTS tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stage_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    position INT NOT NULL,
    status ENUM(
        'pending',
        'in_progress',
        'awaiting_approval',
        'paused',
        'completed',
        'blocked'
    ) DEFAULT 'pending' NOT NULL,

    UNIQUE (stage_id, position),

    FOREIGN KEY (stage_id)
        REFERENCES stages(id)
);

-- Conversation management

CREATE TABLE IF NOT EXISTS conversations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    project_id INT NULL,
    title VARCHAR(255),
    mode ENUM('mentor', 'developer')
        NOT NULL DEFAULT 'mentor',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (project_id)
        REFERENCES projects(id)
);

-- Conversation message history

CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    conversation_id INT NOT NULL,
    role ENUM('user', 'assistant') NOT NULL,
    content LONGTEXT NOT NULL,
    mode ENUM('mentor', 'developer') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (conversation_id)
        REFERENCES conversations(id)
);

-- Academy: Developer learning profile

-- Academy: Learner profiles

CREATE TABLE IF NOT EXISTS learning_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    display_name VARCHAR(255) NOT NULL,
    profile_image_path VARCHAR(1024),
    background TEXT,
    technical_knowledge TEXT,
    career_objectives TEXT,
    areas_of_interest TEXT,
    project_ambitions TEXT,
    learning_preferences TEXT,
    learning_challenges TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);

-- Academy: Persistent learner selection

CREATE TABLE IF NOT EXISTS academy_settings (
    id INT PRIMARY KEY DEFAULT 1,
    selected_learner_id INT DEFAULT NULL,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (selected_learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE SET NULL,

    CHECK (id = 1)
);

-- Academy: Curriculum versions

CREATE TABLE IF NOT EXISTS curricula (
    id INT AUTO_INCREMENT PRIMARY KEY,
    learner_id INT NOT NULL,
    version INT NOT NULL DEFAULT 1,
    title VARCHAR(255) NOT NULL,
    overview TEXT,
    status ENUM(
        'draft',
        'active',
        'completed',
        'superseded'
    ) NOT NULL DEFAULT 'draft',

    active_learner_id INT GENERATED ALWAYS AS (
        CASE
            WHEN status = 'active' THEN learner_id
            ELSE NULL
        END
    ) STORED,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,

    UNIQUE (learner_id, version),
    UNIQUE (active_learner_id),

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE RESTRICT
);


-- Academy: Curriculum levels

CREATE TABLE IF NOT EXISTS curriculum_levels (
    id INT AUTO_INCREMENT PRIMARY KEY,
    curriculum_id INT NOT NULL,
    level_number INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    learning_objectives TEXT,

    status ENUM(
        'locked',
        'available',
        'in_progress',
        'completed'
    ) NOT NULL DEFAULT 'locked',

    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (curriculum_id, level_number),

    FOREIGN KEY (curriculum_id)
        REFERENCES curricula(id)
        ON DELETE CASCADE
);

-- Academy: Curriculum learning topics

CREATE TABLE IF NOT EXISTS curriculum_topics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    level_id INT NOT NULL,
    position INT NOT NULL,

    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,

    category ENUM(
        'technical',
        'mindset'
    ) NOT NULL,

    learning_objectives TEXT NOT NULL,
    assessment_criteria TEXT NOT NULL,
    practical_application TEXT NOT NULL,

    taught_at TIMESTAMP NULL,
    understood_at TIMESTAMP NULL,
    applied_at TIMESTAMP NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (level_id, position),

    FOREIGN KEY (level_id)
        REFERENCES curriculum_levels(id)
        ON DELETE CASCADE
);

-- Academy: Curriculum projects

CREATE TABLE IF NOT EXISTS curriculum_projects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    level_id INT NOT NULL,
    project_id INT DEFAULT NULL,

    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    purpose TEXT NOT NULL,
    technical_requirements TEXT NOT NULL,
    acceptance_criteria TEXT NOT NULL,
    technology_stack JSON NOT NULL,

    specification_markdown LONGTEXT,
    local_path VARCHAR(1024),
    local_url VARCHAR(1024),
    github_url VARCHAR(1024),

    status ENUM(
        'not_started',
        'setting_up',
        'setup_failed',
        'ready',
        'in_progress',
        'completed'
    ) NOT NULL DEFAULT 'not_started',

    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (level_id),
    UNIQUE (project_id),

    FOREIGN KEY (level_id)
        REFERENCES curriculum_levels(id)
        ON DELETE CASCADE,

    FOREIGN KEY (project_id)
        REFERENCES projects(id)
        ON DELETE RESTRICT
);


-- Academy: Automated project setup jobs

CREATE TABLE IF NOT EXISTS project_setup_jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    curriculum_project_id INT NOT NULL,

    status ENUM(
        'pending',
        'running',
        'completed',
        'failed',
        'interrupted'
    ) NOT NULL DEFAULT 'pending',

    current_step VARCHAR(255),
    progress_percentage TINYINT UNSIGNED DEFAULT 0,
    progress_message TEXT,
    completed_steps JSON,
    error_message TEXT,

    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CHECK (progress_percentage <= 100),

    FOREIGN KEY (curriculum_project_id)
        REFERENCES curriculum_projects(id)
        ON DELETE CASCADE
);

-- Academy: Learning resources

CREATE TABLE IF NOT EXISTS learning_resources (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,

    title VARCHAR(500) NOT NULL,
    description TEXT,
    source_name VARCHAR(255),
    resource_url VARCHAR(2048) NOT NULL,
    thumbnail_url VARCHAR(2048),

    resource_type ENUM(
        'video',
        'article',
        'documentation',
        'research_paper',
        'book'
    ) NOT NULL,

    duration_minutes INT UNSIGNED,
    recommendation_reason TEXT,

    is_required BOOLEAN NOT NULL DEFAULT FALSE,

    status ENUM(
        'assigned',
        'in_progress',
        'completed',
        'skipped'
    ) NOT NULL DEFAULT 'assigned',

    assigned_by ENUM(
        'astra',
        'learning_assistant'
    ) NOT NULL,

    assignment_reason ENUM(
        'curriculum',
        'knowledge_gap',
        'additional_reading'
    ) NOT NULL DEFAULT 'curriculum',

    position INT NOT NULL DEFAULT 1,

    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CHECK (
        is_required = FALSE
        OR resource_type = 'video'
    ),

    FOREIGN KEY (topic_id)
        REFERENCES curriculum_topics(id)
        ON DELETE CASCADE
);

-- Academy: Mentor sessions

CREATE TABLE IF NOT EXISTS mentor_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    learner_id INT NOT NULL,
    level_id INT NOT NULL,
    curriculum_project_id INT NOT NULL,
    conversation_id INT DEFAULT NULL,
    teaching_topic_id INT DEFAULT NULL,

    phase ENUM(
        'teach_understand',
        'build',
        'debrief'
    ) NOT NULL DEFAULT 'teach_understand',

    status ENUM(
        'active',
        'paused',
        'completed',
        'interrupted'
    ) NOT NULL DEFAULT 'active',

    assessment_deferred BOOLEAN NOT NULL DEFAULT FALSE,

    session_objectives TEXT,
    resume_context LONGTEXT,

    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE CASCADE,

    FOREIGN KEY (level_id)
        REFERENCES curriculum_levels(id)
        ON DELETE CASCADE,

    FOREIGN KEY (curriculum_project_id)
        REFERENCES curriculum_projects(id)
        ON DELETE CASCADE,

    FOREIGN KEY (conversation_id)
        REFERENCES conversations(id)
        ON DELETE SET NULL,

    FOREIGN KEY (teaching_topic_id)
        REFERENCES curriculum_topics(id)
        ON DELETE SET NULL
);


-- Academy: Learning diary

CREATE TABLE IF NOT EXISTS learning_diary (
    id INT AUTO_INCREMENT PRIMARY KEY,
    learner_id INT NOT NULL,
    session_id INT NOT NULL,

    session_summary TEXT NOT NULL,
    topics_taught TEXT,
    understanding_demonstrated TEXT,
    independent_work TEXT,
    assisted_work TEXT,
    observed_strengths TEXT,
    knowledge_gaps TEXT,
    project_progress TEXT,
    mindset_development TEXT,
    curriculum_adjustments TEXT,
    recommended_learning TEXT,
    next_session_objectives TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (session_id),

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE CASCADE,

    FOREIGN KEY (session_id)
        REFERENCES mentor_sessions(id)
        ON DELETE CASCADE
);


-- Academy: Cumulative learner education summary

CREATE TABLE IF NOT EXISTS learner_education_summary (
    learner_id INT PRIMARY KEY,

    educational_summary LONGTEXT,
    demonstrated_knowledge LONGTEXT,
    practical_experience LONGTEXT,
    mindset_development TEXT,
    outstanding_knowledge_gaps TEXT,
    completed_levels_summary LONGTEXT,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE CASCADE
);

-- Academy: Learner competencies

CREATE TABLE IF NOT EXISTS learner_competencies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    learner_id INT NOT NULL,

    title VARCHAR(255) NOT NULL,
    description TEXT,

    category ENUM(
        'technical',
        'mindset'
    ) NOT NULL,

    proficiency ENUM(
        'unassessed',
        'introduced',
        'developing',
        'competent',
        'advanced'
    ) NOT NULL DEFAULT 'unassessed',

    assessment_summary TEXT,

    first_demonstrated_at TIMESTAMP NULL,
    last_assessed_at TIMESTAMP NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (learner_id, title),

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE CASCADE
);


-- Academy: Learning assessments

CREATE TABLE IF NOT EXISTS learning_assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    topic_id INT NOT NULL,
    competency_id INT DEFAULT NULL,

    assessment_type ENUM(
        'discussion',
        'practical',
        'problem_solving',
        'reflection'
    ) NOT NULL,

    outcome ENUM(
        'demonstrated',
        'partially_demonstrated',
        'not_demonstrated',
        'deferred'
    ) NOT NULL,

    independence ENUM(
        'independent',
        'guided',
        'ai_assisted',
        'unassessed'
    ) NOT NULL DEFAULT 'unassessed',

    evidence TEXT,
    feedback TEXT,
    knowledge_gaps TEXT,
    recommended_action TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (session_id)
        REFERENCES mentor_sessions(id)
        ON DELETE CASCADE,

    FOREIGN KEY (topic_id)
        REFERENCES curriculum_topics(id)
        ON DELETE CASCADE,

    FOREIGN KEY (competency_id)
        REFERENCES learner_competencies(id)
        ON DELETE SET NULL
);


-- Academy: Practical topic application evidence

CREATE TABLE IF NOT EXISTS topic_project_evidence (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    curriculum_project_id INT NOT NULL,
    session_id INT DEFAULT NULL,

    evidence_type ENUM(
        'implementation',
        'architecture',
        'debugging',
        'testing',
        'engineering_decision',
        'mindset',
        'automated_setup'
    ) NOT NULL,

    description TEXT NOT NULL,
    file_reference VARCHAR(1024),
    commit_reference VARCHAR(255),

    verified_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (topic_id)
        REFERENCES curriculum_topics(id)
        ON DELETE CASCADE,

    FOREIGN KEY (curriculum_project_id)
        REFERENCES curriculum_projects(id)
        ON DELETE CASCADE,

    FOREIGN KEY (session_id)
        REFERENCES mentor_sessions(id)
        ON DELETE SET NULL
);

-- Academy: Learner competencies

CREATE TABLE IF NOT EXISTS learner_competencies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    learner_id INT NOT NULL,

    title VARCHAR(255) NOT NULL,
    description TEXT,

    category ENUM(
        'technical',
        'mindset'
    ) NOT NULL,

    proficiency ENUM(
        'unassessed',
        'introduced',
        'developing',
        'competent',
        'advanced'
    ) NOT NULL DEFAULT 'unassessed',

    assessment_summary TEXT,

    first_demonstrated_at TIMESTAMP NULL,
    last_assessed_at TIMESTAMP NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (learner_id, title),

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE CASCADE
);


-- Academy: Learning assessments

CREATE TABLE IF NOT EXISTS learning_assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    topic_id INT NOT NULL,
    competency_id INT DEFAULT NULL,

    assessment_type ENUM(
        'discussion',
        'practical',
        'problem_solving',
        'reflection'
    ) NOT NULL,

    outcome ENUM(
        'demonstrated',
        'partially_demonstrated',
        'not_demonstrated',
        'deferred'
    ) NOT NULL,

    independence ENUM(
        'independent',
        'guided',
        'ai_assisted',
        'unassessed'
    ) NOT NULL DEFAULT 'unassessed',

    evidence TEXT,
    feedback TEXT,
    knowledge_gaps TEXT,
    recommended_action TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (session_id)
        REFERENCES mentor_sessions(id)
        ON DELETE CASCADE,

    FOREIGN KEY (topic_id)
        REFERENCES curriculum_topics(id)
        ON DELETE CASCADE,

    FOREIGN KEY (competency_id)
        REFERENCES learner_competencies(id)
        ON DELETE SET NULL
);


-- Academy: Practical topic application evidence

CREATE TABLE IF NOT EXISTS topic_project_evidence (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    curriculum_project_id INT NOT NULL,
    session_id INT DEFAULT NULL,

    evidence_type ENUM(
        'implementation',
        'architecture',
        'debugging',
        'testing',
        'engineering_decision',
        'mindset',
        'automated_setup'
    ) NOT NULL,

    description TEXT NOT NULL,
    file_reference VARCHAR(1024),
    commit_reference VARCHAR(255),

    verified_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (topic_id)
        REFERENCES curriculum_topics(id)
        ON DELETE CASCADE,

    FOREIGN KEY (curriculum_project_id)
        REFERENCES curriculum_projects(id)
        ON DELETE CASCADE,

    FOREIGN KEY (session_id)
        REFERENCES mentor_sessions(id)
        ON DELETE SET NULL
);

-- Academy: Curriculum revisions

CREATE TABLE IF NOT EXISTS curriculum_revisions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    curriculum_id INT NOT NULL,
    session_id INT DEFAULT NULL,

    revision_type ENUM(
        'knowledge_gap',
        'competency_update',
        'topic_adjustment',
        'project_replacement',
        'career_objective_change',
        'resource_adjustment'
    ) NOT NULL,

    reason TEXT NOT NULL,
    supporting_evidence TEXT,
    previous_state JSON,
    revised_state JSON,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (curriculum_id)
        REFERENCES curricula(id)
        ON DELETE CASCADE,

    FOREIGN KEY (session_id)
        REFERENCES mentor_sessions(id)
        ON DELETE SET NULL
);


-- Academy: Curriculum generation jobs

CREATE TABLE IF NOT EXISTS curriculum_generation_jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    learner_id INT NOT NULL,
    curriculum_id INT DEFAULT NULL,

    generation_type ENUM(
        'initial',
        'regeneration'
    ) NOT NULL DEFAULT 'initial',

    status ENUM(
        'pending',
        'running',
        'completed',
        'failed',
        'interrupted'
    ) NOT NULL DEFAULT 'pending',

    current_stage VARCHAR(255),
    progress_percentage TINYINT UNSIGNED NOT NULL DEFAULT 0,
    progress_message TEXT,
    estimated_seconds_remaining INT UNSIGNED,

    completed_stages JSON,
    generation_context JSON,
    error_message TEXT,

    active_learner_id INT GENERATED ALWAYS AS (
        CASE
            WHEN status IN ('pending', 'running')
            THEN learner_id
            ELSE NULL
        END
    ) STORED,

    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (active_learner_id),

    CHECK (progress_percentage <= 100),

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE RESTRICT,

    FOREIGN KEY (curriculum_id)
        REFERENCES curricula(id)
        ON DELETE SET NULL
);

-- Academy: Learning resource discovery jobs

CREATE TABLE IF NOT EXISTS learning_resource_jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,

    learner_id INT NOT NULL,
    topic_id INT DEFAULT NULL,
    resource_id INT DEFAULT NULL,

    trigger_type ENUM(
        'curriculum_generated',
        'resource_completed',
        'knowledge_gap',
        'curriculum_revised',
        'level_unlocked',
        'manual_retry'
    ) NOT NULL,

    status ENUM(
        'pending',
        'running',
        'completed',
        'failed',
        'interrupted'
    ) NOT NULL DEFAULT 'pending',

    current_stage VARCHAR(255),
    progress_message TEXT,

    search_attempts INT UNSIGNED NOT NULL DEFAULT 0,

    search_history JSON,
    selection_reason TEXT,
    error_message TEXT,

    active_learner_id INT GENERATED ALWAYS AS (
        CASE
            WHEN status IN ('pending', 'running')
            THEN learner_id
            ELSE NULL
        END
    ) STORED,

    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (active_learner_id),

    INDEX idx_resource_jobs_learner (
        learner_id,
        created_at
    ),

    FOREIGN KEY (learner_id)
        REFERENCES learning_profiles(id)
        ON DELETE RESTRICT,

    FOREIGN KEY (topic_id)
        REFERENCES curriculum_topics(id)
        ON DELETE SET NULL,

    FOREIGN KEY (resource_id)
        REFERENCES learning_resources(id)
        ON DELETE SET NULL
);