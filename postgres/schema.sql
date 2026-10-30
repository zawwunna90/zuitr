CREATE TABLE guitar (
    guitar_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    brand text NOT NULL, -- FENDER, GIBSON, IBANEZ, ESP, etc.
    model text NOT NULL, -- Telecaster, Les Paul, Stratocaster, SG, etc.
    handedness text NOT NULL CHECK (handedness IN ('right','left','both')), -- RIGHT, LEFT
    body_type text NOT NULL (body_type IN ('solid', 'semi_hollow')) , -- currently only solid and semi hollow,  ('hollow', 'acoustic', 'classical' is for later update)
    body_shape text NOT NULL, -- S Type, T Type, LP Type, etc.
    body_material text NOT NULL, -- ASH, BIRCH, MAPLE, OAK, etc.
    pickup_layout text NOT NULL, -- HSS, HSH, HS, HH, etc.
    pickup_output text NOT NULL, -- LOW OUTPUT, HIGH OUTPUT, etc.
    pickup_type text NOT NULL, -- PICKUP, PREAMP, etc.
    pickup_active boolean NOT NULL, -- TRUE, FALSE
    magnet_type text, -- NEODYMIUM, ALNiCo, etc.
    bridge_type text NOT NULL, -- fixed, vintage_trem, floating, evertune, bigsby, etc.
    neck_joint text NOT NULL, -- bolt_on, set_neck, neck_through, etc.
    neck_material text NOT NULL, -- wood, metal, etc.
    neck_profile text NOT NULL, -- thin_c, medium_c, chunky_c, etc.
    neck_scale_length_inches numeric NOT NULL CHECK (neck_scale_length_inches > 0), -- 24.75, 25.5, etc.
    fret_count int NOT NULL CHECK (fret_count > 0), -- 22, 24, etc. 
    fret_material text NOT NULL, -- Nickel-Silver, Stainless Steel, Gold Alloy, etc.
    fingerboard_material text NOT NULL, -- rosewood, maple, ebony, etc.
    fingerboard_radius numeric NOT NULL CHECK (fingerboard_radius > 0), -- 12, 14, etc.
    string_count int NOT NULL (string_count > 0), -- 4, 5, 6, 7, 8, etc.
    is_multiscale boolean NOT NULL, -- TRUE, FALSE    -- If true, the guitar has a scale length of 25.5 inches in Low E string and a scale length of 24.75 inches in High E string
    weight_kg numeric CHECK (weight_kg > 0), -- 3.5, 4.0, etc.
    year numeric CHECK (year > 1850),
    image_url text, -- https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png
    source_url text, -- https://www.google.com
    spec_checked_at date, -- 2026-01-01
    -- price_eur numeric NOT NULL, -- 1000, 1500, etc.
    -- upgrade_route text, -- upgrade route is always available for every guitar but it should be called modding for high end guitar which already used best of industrial standard and do not need to upgrade normally
    created_at timestamp DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE genres ( 
    genre_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY
    guitar_id bigint not null REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    name TEXT NOT NULL, -- alternative, modern rock, blues, jazz, rock. etc.
    description TEXT, 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE question (
    question_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code text unique NOT NULL, -- S1, A1, B5 and the rest
    question_text text NOT NULL, -- the question as the buyer reads it
    help_text text, -- the help text as the buyer reads it
    min_depth text NOT NULL, -- plain, standard or technical: the lowest setting at which it appears
    requires_ownership boolean NOT NULL, -- true for the two questions only guitar owners see
    -- trigger_question_id bigint REFERENCES question (question_id) ON DELETE SET NULL, -- set for a follow-up, such as the amplifier question
    trigger_option_id bigint, -- set for a follow-up, such as the amplifier question
    input_type text NOT NULL CHECK (input_type IN ('text', 'number', 'boolean', 'date', 'select')), -- text, number, boolean, date, etc.
    sort_order int NOT NULL -- position in the sequence
);

CREATE TABLE attribute (
    attribute_id bigint GENERATED ALWAYS AS IDENTITY Primary Key,
    code text unique NOT NULL, -- pickup_type, scale_length, body_shape, bridge_type, neck_joint, weight_kg
    label text NOT NULL,
    data_type text NOT NULL CHECK (data_type IN ('text', 'number', 'boolean', 'date')),
    applied_to text NOT NULL -- currently only for solid body.
);


CREATE TABLE option (
    option_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    question_id bigint not null REFERENCES question (question_id) ON DELETE CASCADE, -- the question it belongs to
    label text NOT NULL, -- the label of the option
    glossary_text text NOT NULL, -- the glossary text of the option
    image_url text, -- the image url of the option
    image_alt text, -- the shape name as text, so the question still works with a screen reader
    audio_url text, -- the audio url of the option
    media_licence text, -- the media licence of the option
    option_text text NOT NULL, -- the option as the buyer reads it
    option_value text NOT NULL, -- the value of the option
    sort_order int NOT NULL -- position in the list of options for the question
);

ALTER TABLE question
    ADD CONSTRAINT fk_question_trigger_option
    FOREIGN KEY (trigger_option_id) REFERENCES option (option_id)
    ON DELETE SET NULL;

CREATE TABLE option_factor (
    option_factor_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY Key,
    option_id bigint not null REFERENCES option (option_id) ON DELETE CASCADE, -- user answer this factor explains
    attribute_id bigint not null REFERENCES attribute (attribute_id), 
    -- attribute_code text NOT NULL, -- what it points at, taken from the attribute list
    target_value text NOT NULL, -- the value this answer favours, such as humbucker, single coil, etc.
    weight int NOT NULL, -- the weight of the factor and how much it moves the ranking
    rank int not null, -- its position in the ordered explanation panel
    explanation text , -- the explanation of the factor
    is_disputed boolean not null -- true for body wood, so the panel can say the claim is contested
);

CREATE TABLE guitar_upgrade_route (
    upgrade_route_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guitar_id  bigint not null REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    upgrade_route_type text NOT NULL, -- neck, bridge, pickup, etc.
    upgrade_route_description text NOT NULL, -- 
    upgrade_route_cost numeric NOT NULL CHECK (upgrade_route_cost >= 0), -- 100, 150, etc.
    upgrade_route_url text -- https://www.google.com
);

CREATE TABLE country ( -- https://josealopez.dev/en/blog/sql-address-database-schema
    iso_code text not null PRIMARY KEY,
    country_name text not NULL,
    currency_code VARCHAR(3) not null -- Based on the ISO 4217 Currency Codes standard.
);

CREATE TABLE retailer (
    retailer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text not null,
    affiliate_parameter text not null, -- is the tracking parameter added to that shop's links
    shipping_to text not null
);

CREATE TABLE offer (
    offer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guitar_id bigint UNIQUE not null REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    retailer_id bigint UNIQUE not null REFERENCES retailer (retailer_id) ON DELETE CASCADE,
    country_code text UNIQUE not null REFERENCES country (iso_code), 
    price numeric not NULL CHECK (price >= 0), 
    currency_code varchar(3) not NULL, 
    product_url text not NULL, 
    affiliate_url text, 
    in_stock boolean NOT null DEFAULT TRUE, 
    price_checked_at timestamp DEFAULT CURRENT_TIMESTAMP

);

CREATE TABLE app_user (
    app_user_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email text UNIQUE NOT NULL, 
    password_hash text NOT NULL, 
    display_name text NOT NULL, 
    created_at timestamp DEFAULT CURRENT_TIMESTAMP,
    deleted_at timestamp
);

CREATE TABLE session (
    session_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    app_user_id bigint REFERENCES app_user (app_user_id) ON DELETE SET NULL, -- nullable for anonymous recommendation sessions
    country_code text REFERENCES country (iso_code), 
    depth text NOT NULL, -- plain, standard, technical
    owns_guitar boolean NOT NULL DEFAULT FALSE, 
    budget_max numeric CHECK (budget_max >= 0), 
    handedness text CHECK (handedness IN ('right', 'left', 'both')), -- RIGHT, LEFT
    condition_pref text CHECK (condition_pref IN ('new', 'used', 'any')), -- NEW, USED, ANY
    started_at timestamp DEFAULT CURRENT_TIMESTAMP,
    last_seen_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE answer (
    answer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id bigint NOT NULL UNIQUE REFERENCES session (session_id) ON DELETE CASCADE,
    question_id bigint NOT NULL UNIQUE REFERENCES question (question_id) ON DELETE CASCADE,
    option_id bigint UNIQUE REFERENCES option (option_id) ON DELETE SET NULL, 
    value_text text, 
    value_number numeric, 
    answered_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE owned_guitar(
    owned_guitar_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    app_user_id bigint REFERENCES app_user (app_user_id) ON DELETE CASCADE,
    session_id bigint NOT NULL REFERENCES session (session_id) ON DELETE CASCADE,
    guitar_id bigint REFERENCES guitar (guitar_id) ON DELETE SET NULL, -- can be null if custom text matched via named_model
    described_attributes text, -- json or text description if model isn't in catalog
    lacks text -- what the user feels it lacks
  
);

CREATE TABLE named_model (
    named_model_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id bigint NOT NULL REFERENCES session (session_id) ON DELETE CASCADE, 
    raw_text text NOT NULL, -- what the user typed when searching a model
    matched_guitar_id bigint REFERENCES guitar (guitar_id) ON DELETE SET NULL, 
    matched_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE guitar_spec (
    guitar_spec_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guitar_id bigint NOT NULL REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    spec_key text NOT NULL, -- e.g, 'nut_material', 'string_gauge', 'case_included'
    spec_value text NOT NULL -- e.g, 'Graph Tech TUSQ', '009-042', 'Hard Shell Case'
);

CREATE TABLE recommendation_run (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id bigint NOT NULL REFERENCES session (session_id) ON DELETE CASCADE,
    candidates_before_filters int NOT NULL CHECK (candidates_before_filters >= 0), -- number of guitars before constraints
    candidates_after_filters int NOT NULL candidates_after_filters int NOT NULL CHECK (candidates_after_filters >= 0),  -- number of guitars remaining after filtering
    shortfall_reason text,   -- why a shortlist came back thin
    conflict_flagged boolean NOT NULL DEFAULT FALSE, -- flag if conflicting answers occurred
    ran_at timestamp DEFAULT CURRENT_TIMESTAMP    -- when this evaluation run occurred
);

CREATE TABLE recommendation (
    recommendation_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY Key,
    run_id bigint NOT NULL REFERENCES recommendation_run (run_id) ON DELETE CASCADE,
    guitar_id bigint NOT NULL REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    offer_id bigint REFERENCES offer (offer_id) ON DELETE SET NULL, -- links to the specific retailer offer priced for the session's country
    rank int NOT NULL CHECK (rank > 0), -- position in the shortlist ranking
    score numeric NOT NULL CHECK (score >= 0), -- match score calculation
    is_near_miss boolean NOT NULL DEFAULT FALSE, -- true if it is a near-miss candidate
    failed_limit text -- the specific limit it failed if it is a near miss
);

CREATE TABLE recommendation_reason (
    recommendation_reason_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    recommendation_id bigint NOT NULL REFERENCES recommendation (recommendation_id) ON DELETE CASCADE,
    option_factor_id bigint NOT NULL REFERENCES option_factor (option_factor_id) ON DELETE CASCADE, 
    contribution numeric NOT NULL, -- how much this factor contributed to the score
    shown boolean NOT NULL DEFAULT TRUE -- whether this reason text was rendered to the buyer
);