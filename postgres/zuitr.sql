CREATE DATABASE zuitr;
CREATE USER zuitr WITH PASSWORD 'zuitr';

\c zuitr

CREATE TABLE guitar (
    guitar_id bigint GENERATED ALWAYS AS IDENTITY,
    brand text NOT NULL, -- FENDER, GIBSON, IBANEZ, ESP, etc.
    model text NOT NULL, -- Telecaster, Les Paul, Stratocaster, SG, etc.
    handedness text NOT NULL, -- RIGHT, LEFT
    body_type text NOT NULL, -- Electric, Acoustic, etc.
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
    neck_scale_length_inches numeric NOT NULL, -- 24.75, 25.5, etc.
    fret_count int NOT NULL, -- 22, 24, etc.
    fret_material text NOT NULL, -- rosewood, maple, ebony, etc.
    fingerboard_material text NOT NULL, -- rosewood, maple, ebony, etc.
    fingerboard_radius numeric NOT NULL, -- 12, 14, etc.
    string_count int NOT NULL, -- 6, 7, 8, etc.
    is_multiscale boolean NOT NULL, -- TRUE, FALSE    -- If true, the guitar has a scale length of 25.5 inches in Low E string and a scale length of 24.75 inches in High E string
    weight_kg numeric, -- 3.5, 4.0, etc.
    year numeric,
    image_url text, -- https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png
    source_url text, -- https://www.google.com
    spec_checked_at date, -- 2026-01-01
    -- price_eur numeric NOT NULL, -- 1000, 1500, etc.
    upgrade_route text, -- upgrade route is always available for every guitar but it should be called modding for high end guitar which already used best of industrial standard and do not need to upgrade normally
    created_at timestamp DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guitar_id)
);

CREATE TABLE question (
    question_id bigint GENERATED ALWAYS AS IDENTITY,
    code text unique NOT NULL, -- S1, A1, B5 and the rest
    question_text text NOT NULL, -- the question as the buyer reads it
    help_text text, -- the help text as the buyer reads it
    min_depth text NOT NULL, -- plain, standard or technical: the lowest setting at which it appears
    requires_ownership boolean NOT NULL, -- true for the two questions only guitar owners see
    trigger_question_id int , -- set for a follow-up, such as the amplifier question
    trigger_option_id int, -- set for a follow-up, such as the amplifier question
    input_type text NOT NULL, -- text, number, boolean, date, etc.
    sort_order int NOT NULL, -- position in the sequence
    PRIMARY KEY (question_id)
    CONSTRAINT fk_trigger_question FOREIGN KEY (trigger_question_id) REFERENCES question (question_id) ON DELETE SET NULL
    CONSTRAINT fk_trigger_option FOREIGN KEY (trigger_option_id) REFERENCES option (option_id) ON DELETE SET NULL;
);


CREATE TABLE attribute (
    attribute_id bigint GENERATED ALWAYS AS IDENTITY,
    code text unique NOT NULL, -- pickup_type, scale_length, body_shape, bridge_type, neck_joint, weight_kg
    label text NOT NULL,
    data_type text NOT NULL,
    applied_to text NOT NULL, -- currently only for solid body.
    Primary Key (attribute_id)
);


CREATE TABLE option (
    option_id bigint GENERATED ALWAYS AS IDENTITY,
    question_id bigint NOT NULL, -- the question it belongs to
    label text NOT NULL, -- the label of the option
    glossary_text text NOT NULL, -- the glossary text of the option
    image_url text, -- the image url of the option
    image_alt text, -- the shape name as text, so the question still works with a screen reader
    audio_url text, -- the audio url of the option
    media_licence text, -- the media licence of the option
    option_text text NOT NULL, -- the option as the buyer reads it
    option_value text NOT NULL, -- the value of the option
    sort_order int NOT NULL, -- position in the list of options for the question
    PRIMARY KEY (option_id)
    CONSTRAINT fk_question_id FOREIGN KEY (question_id) REFERENCES question (question_id) ON DELETE CASCADE
);

CREATE TABLE option_factor (
    option_factor_id bigint GENERATED ALWAYS AS IDENTITY,
    option_id bigint NOT NULL, -- user answer this factor explains
    attribute_id int NOT null, 
    attribute_code text NOT NULL, -- what it points at, taken from the attribute list
    target_value text NOT NULL, -- the value this answer favours, such as humbucker, single coil, etc.
    weight int NOT NULL, -- the weight of the factor and how much it moves the ranking
    rank int not null, -- its position in the ordered explanation panel
    explanation text , -- the explanation of the factor
    is_disputed boolean not null, -- true for body wood, so the panel can say the claim is contested
    PRIMARY KEY (option_factor_id)
    CONSTRAINT fk_option_factor FOREIGN KEY (option_id) REFERENCES option (option_id) ON DELETE CASCADE
    CONSTRAINT fk_attribute_factor FOREIGN KEY (attribute_id) REFERENCES attribute (attribute_id)
);

CREATE TABLE guitar_upgrade_route (
    upgrade_route_id bigint GENERATED ALWAYS AS IDENTITY,
    guitar_id bigint NOT NULL,
    upgrade_route_type text NOT NULL, -- neck, bridge, pickup, etc.
    upgrade_route_description text NOT NULL, -- 
    upgrade_route_cost numeric NOT NULL, -- 100, 150, etc.
    upgrade_route_url text, -- https://www.google.com
    PRIMARY KEY (upgrade_route_id),
    CONSTRAINT fk_guitar_upgrade FOREIGN KEY (guitar_id) REFERENCES guitar (guitar_id) ON DELETE CASCADE
);

CREATE TABLE country ( -- https://josealopez.dev/en/blog/sql-address-database-schema
    iso_code text not null,
    country_name text not NULL,
    curreny_code VARCHAR(3) not null, -- Based on the ISO 4217 Currency Codes standard.
    PRIMARY KEY (iso_code)
);

CREATE TABLE retailer (
    retailer_id bigint GENERATED ALWAYS AS IDENTITY,
    name text not null,
    affiliate_parameter text not null, -- is the tracking parameter added to that shop's links
    shipping_to text not null,
    PRIMARY KEY (retailer_id)
);

CREATE TABLE offer (
    offer_id bigint GENERATED ALWAYS AS IDENTITY,
    guitar_id bigint not NULL, 
    retailer_id bigint not null, 
    country_code text not NULL, 
    price numeric not NULL, 
    currency_code varchar(3) not NULL, 
    product_url text not NULL, 
    affiliate_url text, 
    in_stock boolean NOT null DEFAULT TRUE, 
    price_checked_at timestamp DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (offer_id),
    CONSTRAINT fk_offer_guitar FOREIGN KEY (guitar_id) REFERENCES guitar (guitar_id) ON DELETE CASCADE,
    CONSTRAINT fk_offer_retailer FOREIGN KEY (retailer_id) REFERENCES retailer (retailer_id) ON DELETE CASCADE,
    CONSTRAINT fk_offer_country FOREIGN KEY (country_code) REFERENCES country (iso_code)
);

CREATE TABLE app_user (
    app_user_id bigint GENERATED ALWAYS AS IDENTITY,
    email text UNIQUE NOT NULL, 
    password_hash text NOT NULL, 
    display_name text NOT NULL, 
    created_at timestamp DEFAULT CURRENT_TIMESTAMP,
    deleted_at timestamp,
    PRIMARY KEY (app_user_id)
);

CREATE TABLE session (
    session_id bigint GENERATED ALWAYS AS IDENTITY,
    app_user_id bigint, -- nullable for anonymous recommendation sessions
    country_code text, 
    depth text NOT NULL, -- plain, standard, technical
    owns_guitar boolean NOT NULL DEFAULT FALSE, 
    budget_max numeric, 
    handedness text, -- RIGHT, LEFT
    condition_pref text, -- NEW, USED, ANY
    started_at timestamp DEFAULT CURRENT_TIMESTAMP,
    last_seen_at timestamp DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (session_id),
    CONSTRAINT fk_session_user FOREIGN KEY (app_user_id) REFERENCES app_user (app_user_id) ON DELETE SET NULL,
    CONSTRAINT fk_session_country FOREIGN KEY (country_code) REFERENCES country (iso_code)
);

CREATE TABLE answer (
    answer_id bigint GENERATED ALWAYS AS IDENTITY,
    session_id bigint NOT NULL, 
    question_id bigint NOT NULL, 
    option_id bigint, 
    value_text text, 
    value_number numeric, 
    answered_at timestamp DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (answer_id),
    CONSTRAINT fk_answer_session FOREIGN KEY (session_id) REFERENCES session (session_id) ON DELETE CASCADE,
    CONSTRAINT fk_answer_question FOREIGN KEY (question_id) REFERENCES question (question_id) ON DELETE CASCADE,
    CONSTRAINT fk_answer_option FOREIGN KEY (option_id) REFERENCES option (option_id) ON DELETE SET NULL
);

CREATE TABLE owned_guitar(
    owned_guitar_id bigint GENERATED ALWAYS AS IDENTITY,
    app_user_id bigint, 
    session_id bigint NOT NULL, 
    guitar_id bigint, -- Can be null if custom text matched via named_model
    described_attributes text, -- JSON or text description if model isn't in catalog
    lacks text, -- What the user feels it lacks
    PRIMARY KEY (owned_guitar_id),
    CONSTRAINT fk_owned_user FOREIGN KEY (app_user_id) REFERENCES app_user (app_user_id) ON DELETE CASCADE,
    CONSTRAINT fk_owned_session FOREIGN KEY (session_id) REFERENCES session (session_id) ON DELETE CASCADE,
    CONSTRAINT fk_owned_guitar FOREIGN KEY (guitar_id) REFERENCES guitar (guitar_id) ON DELETE SET NULL
);

CREATE TABLE named_model (
    named_model_id bigint GENERATED ALWAYS AS IDENTITY,
    session_id bigint NOT NULL, 
    raw_text text NOT NULL, -- What the user typed when searching/describing a model
    matched_guitar_id bigint, 
    matched_at timestamp DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (named_model_id),
    CONSTRAINT fk_named_session FOREIGN KEY (session_id) REFERENCES session (session_id) ON DELETE CASCADE,
    CONSTRAINT fk_named_guitar FOREIGN KEY (matched_guitar_id) REFERENCES guitar (guitar_id) ON DELETE SET NULL
);

CREATE TABLE guitar_spec (
    guitar_spec_id bigint GENERATED ALWAYS AS IDENTITY,
    guitar_id bigint NOT NULL,
    spec_key text NOT NULL, -- e.g., 'nut_material', 'string_gauge', 'case_included'
    spec_value text NOT NULL, -- e.g., 'Graph Tech TUSQ', '009-042', 'Hard Shell Case'
    PRIMARY KEY (guitar_spec_id),
    CONSTRAINT fk_spec_guitar FOREIGN KEY (guitar_id) REFERENCES guitar (guitar_id) ON DELETE CASCADE
);