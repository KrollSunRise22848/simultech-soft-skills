CREATE SCHEMA IF NOT EXISTS SIMULTECH;

CREATE TABLE IF NOT EXISTS SIMULTECH.soft_skills (
    id BIGINT PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS SIMULTECH.profession_soft_skills (
    profession VARCHAR(64) NOT NULL,
    soft_skill_id BIGINT NOT NULL REFERENCES SIMULTECH.soft_skills(id),
    importance INTEGER NOT NULL CHECK (importance BETWEEN 1 AND 5),
    PRIMARY KEY (profession, soft_skill_id)
);

CREATE TABLE IF NOT EXISTS SIMULTECH.training_methods (
    id BIGINT PRIMARY KEY,
    soft_skill_id BIGINT NOT NULL REFERENCES SIMULTECH.soft_skills(id),
    description VARCHAR(500) NOT NULL
);
