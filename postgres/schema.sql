-- =====================================================================
-- Zuitr -- table definitions.
--
--   psql -d zuitr -f postgres/schema.sql
--
-- Order matters: a table cannot reference one that does not exist yet.
-- Run postgres/bootstrap.sql once first; run postgres/seed.sql after.
-- =====================================================================


-- ---------------------------------------------------------------------
-- Catalogue
-- ---------------------------------------------------------------------

-- One instrument. Specification only -- price lives on offer, because the
-- same guitar costs different amounts in different shops and countries,
-- and a price goes stale while a specification does not.
CREATE TABLE guitar (
    guitar_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    brand text NOT NULL,
    model text NOT NULL,
    handedness text NOT NULL CHECK (handedness IN ('right','left','both')),
    body_type text NOT NULL CHECK (body_type IN ('solid','semi_hollow')),
    body_shape text NOT NULL CHECK (body_shape IN
        ('s_type','t_type','lp_type','sg_type','offset','v_type','explorer','headless','modern')),
    body_material text NOT NULL,
    pickup_layout text NOT NULL CHECK (pickup_layout IN
        ('SSS','SS','HH','HSS','HSH','HS','H','P90','other')),
    pickup_output text NOT NULL CHECK (pickup_output IN ('low','medium','high')),
    pickup_type text NOT NULL CHECK (pickup_type IN ('single_coil','humbucker','p90','mixed')),
    pickup_active boolean NOT NULL,
    magnet_type text CHECK (magnet_type IN ('alnico','ceramic','neodymium')),
    bridge_type text NOT NULL CHECK (bridge_type IN
        ('fixed','vintage_trem','floating','evertune','bigsby','wraparound')),
    neck_joint text NOT NULL CHECK (neck_joint IN ('bolt_on','set_neck','neck_through')),
    neck_material text NOT NULL,
    neck_profile text,                -- Ibanez name theirs; most makers do not
    neck_scale_length_inches numeric NOT NULL CHECK (neck_scale_length_inches > 0),
    fret_count int NOT NULL CHECK (fret_count > 0),
    fret_material text,               -- rarely published below the boutique tier
    fingerboard_material text NOT NULL,
    fingerboard_radius numeric CHECK (fingerboard_radius > 0),  -- often unpublished
    string_count int NOT NULL CHECK (string_count > 0),
    is_multiscale boolean NOT NULL,
    weight_kg numeric CHECK (weight_kg > 0),
    year numeric CHECK (year > 1850),
    image_url text,
    source_url text,          -- where the specification was read from
    spec_checked_at date,     -- when it was last verified
    created_at timestamp DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp DEFAULT CURRENT_TIMESTAMP
);

-- The long tail of specification fields the engine never filters or scores
-- on (nut material, string gauge, case included). Kept out of guitar so
-- that table stays the shape the engine actually uses.
CREATE TABLE guitar_spec (
    guitar_spec_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guitar_id bigint NOT NULL REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    spec_key text NOT NULL,
    spec_value text NOT NULL,
    CONSTRAINT guitar_spec_unique UNIQUE (guitar_id, spec_key)
);

-- How a guitar can be improved later, and roughly what that costs. One
-- guitar has many routes and each route belongs to exactly one guitar,
-- so this is a one-to-many: the foreign key sits on the many side.
CREATE TABLE guitar_upgrade_route (
    upgrade_route_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guitar_id bigint NOT NULL REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    upgrade_route_type text NOT NULL CHECK (upgrade_route_type IN
        ('pickup','bridge','tuners','nut','electronics','frets')),
    upgrade_route_description text NOT NULL,
    upgrade_route_cost numeric NOT NULL CHECK (upgrade_route_cost >= 0),
    upgrade_route_url text
);


-- ---------------------------------------------------------------------
-- Genre  (many-to-many with guitar)
-- ---------------------------------------------------------------------

-- The list of genres the questionnaire offers. A genre belongs to no
-- single guitar, so there is no guitar_id here.
CREATE TABLE genre (
    genre_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code text NOT NULL UNIQUE,     -- 'metal', 'blues' -- what the API sends
    name text NOT NULL UNIQUE,     -- what the buyer reads
    description text,              -- the short gloss shown beside the choice
    created_at timestamp DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp DEFAULT CURRENT_TIMESTAMP
);

-- Which genres a guitar suits, and how well.
--
-- "How many genres does a guitar suit?" Many. "How many guitars suit a
-- genre?" Many. Both answers are many, so neither table can hold the
-- other's key and a third table is required. fit_score belongs to the
-- PAIR -- a Les Paul is excellent for blues and merely usable for metal --
-- which is why it cannot live on either parent.
CREATE TABLE guitar_genre (
    guitar_id bigint NOT NULL REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    genre_id bigint NOT NULL REFERENCES genre (genre_id) ON DELETE CASCADE,
    fit_score smallint NOT NULL CHECK (fit_score BETWEEN 0 AND 100),
    PRIMARY KEY (guitar_id, genre_id)
);

CREATE INDEX guitar_genre_genre_idx ON guitar_genre (genre_id);


-- ---------------------------------------------------------------------
-- Questionnaire
-- ---------------------------------------------------------------------

CREATE TABLE question (
    question_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code text UNIQUE NOT NULL,              -- S1, A1, B5
    question_text text NOT NULL,
    help_text text,
    requires_ownership boolean NOT NULL,    -- only asked of current owners
    trigger_option_id bigint,               -- set for a follow-up question;
                                            -- FK added after option exists
    input_type text NOT NULL CHECK (input_type IN
        ('text','number','boolean','date','select','multi_select')),
    sort_order int NOT NULL
);

-- At which explanation depths a question appears.
--
-- This replaces the earlier min_depth column. A minimum assumes the three
-- depths are a ladder -- that anything shown at 'plain' is also shown at
-- 'standard' and 'technical'. They are not: they are three alternative
-- presentations, so A1 appears only at plain while B5 appears at standard
-- and technical. What has to be stored is a set, not a floor.
CREATE TABLE question_depth (
    question_id bigint NOT NULL REFERENCES question (question_id) ON DELETE CASCADE,
    depth text NOT NULL CHECK (depth IN ('plain','standard','technical')),
    PRIMARY KEY (question_id, depth)
);

CREATE TABLE option (
    option_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    question_id bigint NOT NULL REFERENCES question (question_id) ON DELETE CASCADE,
    label text NOT NULL,            -- what the buyer reads
    option_value text NOT NULL,     -- what the engine matches on
    glossary_text text NOT NULL,    -- the <=15-word gloss shown at choice time
    image_url text,
    image_alt text,                 -- so the question works with a screen reader
    audio_url text,
    media_licence text,             -- every clip carries its licence
    sort_order int NOT NULL,
    CONSTRAINT option_value_unique UNIQUE (question_id, option_value)
);

-- The circular reference between question and option is broken here: the
-- column exists above, the constraint is added once both tables do. It
-- works at insert time because trigger_option_id is nullable.
ALTER TABLE question
    ADD CONSTRAINT fk_question_trigger_option
    FOREIGN KEY (trigger_option_id) REFERENCES option (option_id)
    ON DELETE SET NULL;

CREATE TABLE attribute (
    attribute_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code text UNIQUE NOT NULL,      -- pickup_output, scale_length, body_shape
    label text NOT NULL,
    data_type text NOT NULL CHECK (data_type IN ('text','number','boolean','date')),
    applied_to text NOT NULL
);

-- Why an answer favours a guitar, and by how much.
--
-- NFR-17: the weight the engine ranks by and the sentence the buyer reads
-- are columns of the SAME row, so the application cannot explain one thing
-- and rank by another.
CREATE TABLE option_factor (
    option_factor_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    option_id bigint NOT NULL REFERENCES option (option_id) ON DELETE CASCADE,
    attribute_id bigint NOT NULL REFERENCES attribute (attribute_id),
    target_value text NOT NULL,     -- the value this answer favours
    weight int NOT NULL,            -- how much it moves the ranking
    rank int NOT NULL,              -- position in the explanation panel
    explanation text,
    is_disputed boolean NOT NULL DEFAULT FALSE  -- true for body wood tone claims
);


-- ---------------------------------------------------------------------
-- Geography and commerce
-- ---------------------------------------------------------------------

CREATE TABLE country (
    iso_code text PRIMARY KEY,              -- ISO 3166-1 alpha-2, upper case
    country_name text NOT NULL,
    currency_code varchar(3) NOT NULL       -- ISO 4217
);

CREATE TABLE retailer (
    retailer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL UNIQUE,
    website_url text NOT NULL,
    affiliate_parameter text                -- NULL where we link directly
);

-- Which countries a retailer ships to. "How many countries does a
-- retailer ship to?" Many. "How many retailers ship to a country?" Many.
-- Many-to-many again, so a third table -- not a shipping_to text column.
CREATE TABLE retailer_country (
    retailer_id bigint NOT NULL REFERENCES retailer (retailer_id) ON DELETE CASCADE,
    country_code text NOT NULL REFERENCES country (iso_code),
    PRIMARY KEY (retailer_id, country_code)
);

-- One shop's price for one guitar in one country.
CREATE TABLE offer (
    offer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guitar_id bigint NOT NULL REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    retailer_id bigint NOT NULL REFERENCES retailer (retailer_id) ON DELETE CASCADE,
    country_code text NOT NULL REFERENCES country (iso_code),
    price numeric NOT NULL CHECK (price >= 0),
    currency_code varchar(3) NOT NULL,
    product_url text NOT NULL,
    affiliate_url text,
    in_stock boolean NOT NULL DEFAULT TRUE,
    price_checked_at timestamp DEFAULT CURRENT_TIMESTAMP,
    -- One live offer per guitar per shop per country.
    --
    -- This must be a TABLE-level constraint across the three columns
    -- together. Writing UNIQUE on each column separately would mean each
    -- guitar could appear in only one offer ever, and -- worse -- the
    -- whole table could hold only one Irish offer in total.
    CONSTRAINT offer_unique UNIQUE (guitar_id, retailer_id, country_code)
);

CREATE INDEX offer_country_price_idx ON offer (country_code, price);


-- ---------------------------------------------------------------------
-- Buyer
-- ---------------------------------------------------------------------

-- NFR-8: no card or payment details are stored, here or anywhere else.
-- NFR-9: only a hash of the password is stored, never the password.
-- NFR-18: personal data is collected only where a requirement needs it.
CREATE TABLE app_user (
    app_user_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email text UNIQUE NOT NULL,
    password_hash text NOT NULL,
    display_name text NOT NULL,
    created_at timestamp DEFAULT CURRENT_TIMESTAMP,
    deleted_at timestamp
);

-- One run through the questionnaire.
--
-- FR-32: a guest gets recommendations and nothing identifying them is
-- stored, which is why app_user_id is nullable -- NULL means guest -- and
-- why there is no IP address or user-agent column.
--
-- budget_max, handedness and condition_pref are a cache of the buyer's
-- current answers, kept here so the engine reads one row instead of
-- re-deriving them. The invariant: ONE repository method writes the answer
-- row and updates this cache in a single transaction, and nothing else
-- writes either. If anything else can write one without the other they
-- drift, and the buyer gets a shortlist for a budget they did not choose.
CREATE TABLE session (
    session_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    app_user_id bigint REFERENCES app_user (app_user_id) ON DELETE SET NULL,
    country_code text REFERENCES country (iso_code),
    depth text NOT NULL DEFAULT 'plain' CHECK (depth IN ('plain','standard','technical')),
    owns_guitar boolean NOT NULL DEFAULT FALSE,
    budget_max numeric CHECK (budget_max >= 0),
    handedness text CHECK (handedness IN ('right','left','both')),
    condition_pref text CHECK (condition_pref IN ('new','used','any')),
    started_at timestamp DEFAULT CURRENT_TIMESTAMP,
    last_seen_at timestamp DEFAULT CURRENT_TIMESTAMP
);

-- One answer to one question in one session.
--
-- Three value columns rather than one, because the questionnaire has three
-- kinds of question. Exactly one must be filled, which the CHECK enforces,
-- so the engine never has to defend against a malformed answer.
CREATE TABLE answer (
    answer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id bigint NOT NULL REFERENCES session (session_id) ON DELETE CASCADE,
    question_id bigint NOT NULL REFERENCES question (question_id) ON DELETE CASCADE,
    option_id bigint REFERENCES option (option_id) ON DELETE SET NULL,
    value_text text,
    value_number numeric,
    answered_at timestamp DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT answer_has_exactly_one_value CHECK (
        (CASE WHEN option_id    IS NOT NULL THEN 1 ELSE 0 END) +
        (CASE WHEN value_text   IS NOT NULL THEN 1 ELSE 0 END) +
        (CASE WHEN value_number IS NOT NULL THEN 1 ELSE 0 END) = 1
    )
);

-- A buyer may pick two options for a multi-select question, but not the
-- same option twice. Again this has to span the columns together: UNIQUE
-- on session_id alone would allow one answer per session in total.
CREATE UNIQUE INDEX answer_unique_idx
    ON answer (session_id, question_id, COALESCE(option_id, -1));

CREATE INDEX answer_session_idx ON answer (session_id);

-- A guitar the buyer already owns, and what they feel it lacks (UC-2).
CREATE TABLE owned_guitar (
    owned_guitar_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    app_user_id bigint REFERENCES app_user (app_user_id) ON DELETE CASCADE,
    session_id bigint NOT NULL REFERENCES session (session_id) ON DELETE CASCADE,
    guitar_id bigint REFERENCES guitar (guitar_id) ON DELETE SET NULL,
    described_attributes text,   -- free text when the model is not in the catalogue
    lacks text
);

-- What the buyer typed when naming a model, and what it matched (FR-13).
CREATE TABLE named_model (
    named_model_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id bigint NOT NULL REFERENCES session (session_id) ON DELETE CASCADE,
    raw_text text NOT NULL,
    matched_guitar_id bigint REFERENCES guitar (guitar_id) ON DELETE SET NULL,
    matched_at timestamp DEFAULT CURRENT_TIMESTAMP
);


-- ---------------------------------------------------------------------
-- Results and evaluation
-- ---------------------------------------------------------------------

-- One execution of the engine against one session. Stored rather than
-- recomputed because the evaluation chapter needs to state what the system
-- actually showed a tester, and because NFR-1 needs a measured duration.
CREATE TABLE recommendation_run (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id bigint NOT NULL REFERENCES session (session_id) ON DELETE CASCADE,
    candidates_before_filters int NOT NULL CHECK (candidates_before_filters >= 0),
    candidates_after_filters int NOT NULL CHECK (candidates_after_filters >= 0),
    duration_ms int CHECK (duration_ms >= 0),
    shortfall_reason text,
    conflict_flagged boolean NOT NULL DEFAULT FALSE,
    ran_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX recommendation_run_session_idx ON recommendation_run (session_id);

CREATE TABLE recommendation (
    recommendation_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id bigint NOT NULL REFERENCES recommendation_run (run_id) ON DELETE CASCADE,
    guitar_id bigint NOT NULL REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    offer_id bigint REFERENCES offer (offer_id) ON DELETE SET NULL,
    rank int NOT NULL CHECK (rank > 0),
    score numeric NOT NULL CHECK (score >= 0),
    is_near_miss boolean NOT NULL DEFAULT FALSE,
    failed_limit text CHECK (failed_limit IN
        ('budget','handedness','delivery','strings','scale')),
    clicked_at timestamp,
    CONSTRAINT recommendation_rank_unique UNIQUE (run_id, rank),
    CONSTRAINT near_miss_has_a_reason CHECK (
        (is_near_miss = FALSE AND failed_limit IS NULL) OR
        (is_near_miss = TRUE  AND failed_limit IS NOT NULL)
    )
);

CREATE TABLE recommendation_reason (
    recommendation_reason_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    recommendation_id bigint NOT NULL REFERENCES recommendation (recommendation_id) ON DELETE CASCADE,
    option_factor_id bigint NOT NULL REFERENCES option_factor (option_factor_id) ON DELETE CASCADE,
    contribution numeric NOT NULL,
    shown boolean NOT NULL DEFAULT TRUE
);

-- The usability study (NFR-2). No name, no email, no demographics: a
-- tester is identified by a code written on their paper consent form.
CREATE TABLE survey_response (
    survey_response_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    participant_code text NOT NULL UNIQUE,
    session_id bigint REFERENCES session (session_id) ON DELETE SET NULL,
    sus_scores smallint[] NOT NULL CHECK (array_length(sus_scores, 1) = 10),
    sus_score numeric CHECK (sus_score BETWEEN 0 AND 100),
    trusted_the_reasons boolean,
    free_comment text,
    submitted_at timestamp DEFAULT CURRENT_TIMESTAMP
);
