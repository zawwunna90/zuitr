-- Zuitr -- development seed data.

--     psql -d zuitr -f postgres/seed.sql

-- Re-runnable: it clears the catalogue tables first.

-- These fields are NOT from the retailer page and are curator judgements
-- pending review:
--   * pickup_output (low/medium/high) -- inferred from the pickup model
--   * body_shape    -- the page gives a model name, not a shape class
--   * neck_joint    -- where the page does not state it
--   * every guitar_genre.fit_score
-- They are marked here so the evaluation chapter can say which parts of
-- the catalogue are sourced and which are editorial.

-- *** Prices change. Re-check before any demonstration.


TRUNCATE guitar, genre, guitar_genre, guitar_spec, country, retailer,
         retailer_country, offer, question, question_depth, option, attribute
    RESTART IDENTITY CASCADE;

-- geography

INSERT INTO country (iso_code, country_name, currency_code) VALUES
    ('IE', 'Ireland',        'EUR'),
    ('GB', 'United Kingdom', 'GBP'),
    ('DE', 'Germany',        'EUR');

INSERT INTO retailer (name, website_url, affiliate_parameter) VALUES
    ('Thomann', 'https://www.thomann.ie', NULL);

INSERT INTO retailer_country (retailer_id, country_code)
SELECT r.retailer_id, c.iso_code
FROM retailer r CROSS JOIN country c
WHERE r.name = 'Thomann';

-- genres

INSERT INTO genre (code, name, description) VALUES
    ('metal',   'Metal',         'High-output pickups and a neck that holds low tunings.'),
    ('rock',    'Rock',          'The all-round setup: handles most styles at a push.'),
    ('blues',   'Blues',         'Warmer, lower-output pickups for a softer attack.'),
    ('indie',   'Indie and pop', 'Bright, clean tones; comfort matters more than power.'),
    ('jazz',    'Jazz',          'Smooth, round tone with little distortion.'),
    ('country', 'Country',       'Sharp, snappy attack and clear note separation.');

-- guitars

INSERT INTO guitar (
    brand, model, handedness, body_type, body_shape, body_material,
    pickup_layout, pickup_output, pickup_type, pickup_active, magnet_type,
    bridge_type, neck_joint, neck_material, neck_profile,
    neck_scale_length_inches, fret_count, fret_material,
    fingerboard_material, fingerboard_radius, string_count, is_multiscale,
    source_url, spec_checked_at
) VALUES
    -- 1. Budget all-rounder. The standard first-guitar recommendation.
    ('Yamaha', 'Pacifica 112V', 'right', 'solid', 's_type', 'alder',
    'HSS', 'medium', 'mixed', FALSE, 'alnico',
    'vintage_trem', 'bolt_on', 'maple', NULL,
    25.5, 22, NULL, 'rosewood', NULL, 6, FALSE,
    'https://www.thomann.ie/yamaha_pacifica_112v_vw_rl.htm', DATE '2026-11-02'),

    -- 2. Single coils: the bright, clean end of the catalogue.
    ('Squier', 'Classic Vibe 60s Stratocaster', 'right', 'solid', 's_type', 'nyatoh',
    'SSS', 'low', 'single_coil', FALSE, 'alnico',
    'vintage_trem', 'bolt_on', 'maple', NULL,
    25.5, 21, NULL, 'indian_laurel', NULL, 6, FALSE,
    'https://www.thomann.ie/fender_classic_vibe_60s_strat_car.htm', DATE '2026-11-02'),

    -- 3. Fixed bridge, 24 frets, hot humbuckers -- the metal entry point.
    ('Ibanez', 'RG421EX', 'right', 'solid', 'modern', 'meranti',
    'HH', 'high', 'humbucker', FALSE, NULL,
    'fixed', 'bolt_on', 'maple', 'Wizard III',
    25.5, 24, NULL, 'jatoba', NULL, 6, FALSE,
    'https://www.thomann.ie/ibanez_rg421ex_bkf.htm', DATE '2026-11-02'),

    -- 4. Set neck, short scale, mahogany -- the warm rock/blues voice.
    ('Epiphone', 'Les Paul Standard 60s', 'right', 'solid', 'lp_type', 'mahogany',
    'HH', 'medium', 'humbucker', FALSE, NULL,
    'fixed', 'set_neck', 'mahogany', NULL,
    24.75, 22, NULL, 'rosewood', 12.0, 6, FALSE,
    'https://www.thomann.ie/epiphone_les_paul_standard_60s_ebony_634376.htm', DATE '2026-11-02'),

    -- 5. LEFT-HANDED. Proves the handedness limit removes right-handed stock
    --    for a left-handed buyer, and vice versa.
    ('Harley Benton', 'TE-52 NA LH Vintage Series', 'left', 'solid', 't_type', 'american_ash',
    'SS', 'low', 'single_coil', FALSE, 'alnico',
    'fixed', 'bolt_on', 'maple', NULL,
    25.5, 21, NULL, 'maple', NULL, 6, FALSE,
    'https://www.thomann.ie/harley_benton_te_52_na_lh_vintage_series.htm', DATE '2026-11-02'),

    -- 6. SEVEN STRING. Proves the string-count limit.
    ('Ibanez', 'GRG7221QA', 'right', 'solid', 'modern', 'poplar',
    'HH', 'medium', 'humbucker', FALSE, NULL,
    'fixed', 'bolt_on', 'maple', NULL,
    25.5, 24, NULL, 'new_zealand_pine', NULL, 7, FALSE,
    'https://www.thomann.ie/ibanez_grg7221qa_tks.htm', DATE '2026-11-02'),

    -- 7. SEVEN STRING, MULTISCALE. Proves the fanned-fret exemption in the
    --    scale-length limit: 686mm on the 7th string down to 648mm on the 1st.
    --    scale_length_in holds the longest (bass-side) scale, 686mm = 27".
    ('Ibanez', 'RGMS7 Multiscale', 'right', 'solid', 'modern', 'nyatoh',
    'HH', 'high', 'humbucker', FALSE, NULL,
    'fixed', 'bolt_on', 'maple_walnut_laminate', 'Wizard II-7',
    27.0, 24, NULL, 'jatoba', NULL, 7, TRUE,
    'https://www.thomann.ie/ibanez_rgms7_bk_multiscale.htm', DATE '2026-11-02');


-- offers (Thomann, Ireland, EUR, checked 2026-11-02)

INSERT INTO offer (guitar_id, retailer_id, country_code, price, currency_code,
                   product_url, in_stock, price_checked_at)
SELECT g.guitar_id, r.retailer_id, 'IE', v.price, 'EUR', g.source_url, TRUE,
       TIMESTAMP '2026-11-02 00:00:00'
FROM (VALUES
    ('Pacifica 112V',                 298.00),
    ('Classic Vibe 60s Stratocaster', 399.00),
    ('RG421EX',                       389.00),
    ('Les Paul Standard 60s',         595.00),
    ('TE-52 NA LH Vintage Series',    159.00),
    ('GRG7221QA',                     308.00),
    ('RGMS7 Multiscale',              529.00)
) AS v(model, price)
JOIN guitar g   ON g.model = v.model
JOIN retailer r ON r.name = 'Thomann';


-- genre fit (0-100, curator judgement)

INSERT INTO guitar_genre (guitar_id, genre_id, fit_score)
SELECT g.guitar_id, ge.genre_id, v.fit
FROM (VALUES
    ('Pacifica 112V','metal',45),('Pacifica 112V','rock',80),
    ('Pacifica 112V','blues',75),('Pacifica 112V','indie',80),
    ('Pacifica 112V','jazz',55),('Pacifica 112V','country',65),

    ('Classic Vibe 60s Stratocaster','metal',25),('Classic Vibe 60s Stratocaster','rock',75),
    ('Classic Vibe 60s Stratocaster','blues',90),('Classic Vibe 60s Stratocaster','indie',85),
    ('Classic Vibe 60s Stratocaster','jazz',60),('Classic Vibe 60s Stratocaster','country',80),

    ('RG421EX','metal',90),('RG421EX','rock',75),
    ('RG421EX','blues',35),('RG421EX','indie',40),
    ('RG421EX','jazz',30),('RG421EX','country',20),

    ('Les Paul Standard 60s','metal',60),('Les Paul Standard 60s','rock',90),
    ('Les Paul Standard 60s','blues',85),('Les Paul Standard 60s','indie',60),
    ('Les Paul Standard 60s','jazz',70),('Les Paul Standard 60s','country',40),

    ('TE-52 NA LH Vintage Series','metal',20),('TE-52 NA LH Vintage Series','rock',70),
    ('TE-52 NA LH Vintage Series','blues',80),('TE-52 NA LH Vintage Series','indie',75),
    ('TE-52 NA LH Vintage Series','jazz',55),('TE-52 NA LH Vintage Series','country',90),

    ('GRG7221QA','metal',85),('GRG7221QA','rock',60),
    ('GRG7221QA','blues',25),('GRG7221QA','indie',30),
    ('GRG7221QA','jazz',35),('GRG7221QA','country',15),

    ('RGMS7 Multiscale','metal',95),('RGMS7 Multiscale','rock',60),
    ('RGMS7 Multiscale','blues',20),('RGMS7 Multiscale','indie',25),
    ('RGMS7 Multiscale','jazz',30),('RGMS7 Multiscale','country',10)
) AS v(model, genre_code, fit)
JOIN guitar g  ON g.model = v.model
JOIN genre ge  ON ge.code = v.genre_code;

-- the attributes a recommendation can be justified by 
-- keeping vocalbulary in table instead of hard-coded the names so it doesn't need to change the code when new line added.

INSERT INTO attribute (code, label, data_type, applied_to) 
VALUES
    ('pickup_output', 'Pickup output', 'text', 'guitar'),
    ('pickup_type', 'Pickup type', 'text', 'guitar'),
    ('pickup_active', 'Active pickups', 'boolean', 'guitar'),
    ('bridge_type', 'Bridge type', 'text', 'guitar'),
    ('neck_joint', 'Neck joint', 'text', 'guitar'),
    ('body_type',  'Body type', 'text', 'guitar'),
    ('body_material','Body wood',  'text', 'guitar'),
    ('fret_count', 'Fret count', 'number', 'guitar'),
    ('neck_scale_length_inches','Scale length', 'number', 'guitar');

-- extra specs worth keeping but never filtered on

INSERT INTO guitar_spec (guitar_id, spec_key, spec_value)
SELECT g.guitar_id, v.k, v.val
FROM (VALUES
    ('RGMS7 Multiscale', 'scale_range', '686 mm (7th string) to 648 mm (1st string)'),
    ('RGMS7 Multiscale', 'nut_width', '48 mm'),
    ('RGMS7 Multiscale', 'bridge_model',' Mono Rail'),
    ('RG421EX', 'pickup_model', 'Ibanez Quantum humbuckers'),
    ('GRG7221QA', 'pickup_model', 'Ibanez Infinity R humbuckers'),
    ('Les Paul Standard 60s', 'pickup_model', 'ProBucker 2 (neck) / ProBucker 3 (bridge)'),
    ('Pacifica 112V', 'wiring', '5-way switch, push-pull coil tap'),
    ('TE-52 NA LH Vintage Series', 'pickup_model', 'Roswell TEA Alnico-5 single coils')
) AS v(model, k, val)
JOIN guitar g ON g.model = v.model;

-- the three questions user story 1 needs

INSERT INTO question (code, question_text, help_text, requires_ownership,
                      input_type, sort_order) VALUES
    ('S1', 'Which hand do you play with?',
     'The neck is built one way round. A left-handed player cannot use a right-handed guitar.',
     FALSE, 'select', 1),
    ('S2', 'What is the most you want to spend?',
     'We only show guitars at or below this, including the shop price in your country.',
     FALSE, 'number', 2),
    ('S3', 'What do you mostly want to play?',
     'Pick as many as you like. This decides which guitars come top, not which are shown.',
     FALSE, 'multi_select', 3);

-- all three are asked at every explanation depth: they are the minimum needed to produce a shortlist at all.
INSERT INTO question_depth (question_id, depth)
SELECT q.question_id, d.depth
FROM question q
CROSS JOIN (VALUES ('plain'),('standard'),('technical')) AS d(depth)
WHERE q.code IN ('S1','S2','S3');

INSERT INTO option (question_id, label, option_value, glossary_text, sort_order)
SELECT q.question_id, v.label, v.val, v.gloss, v.ord
FROM (VALUES
    ('S1', 'Right-handed', 'right',
     'You fret with your left hand and strum with your right.', 1),
    ('S1', 'Left-handed',  'left',
     'You fret with your right hand and strum with your left.', 2)
) AS v(code, label, val, gloss, ord)
JOIN question q ON q.code = v.code;

-- the genre options mirror the genre table, so the question cannot offer a style the catalogue knows nothing about.
INSERT INTO option (question_id, label, option_value, glossary_text, sort_order)
SELECT q.question_id, ge.name, ge.code, ge.description,
       ROW_NUMBER() OVER (ORDER BY ge.genre_id)
FROM question q CROSS JOIN genre ge
WHERE q.code = 'S3';

-- reason for an answer favor the guitar (NFR-17)

INSERT INTO option_factor (option_id, attribute_id, target_value, weight, rank, explanation, is_disputed) 
SELECT o.option_id, a.attribute_id, v.target, v.weight, v.ord, v.reason, v.disputed
FROM (VALUES
    ('metal', 'pickup_output', 'high', 30, 1, 'High-output pickups keep individual notes defined under heavy distortion, where lower-output pickups turn muddy.', FALSE),
    ('metal', 'pickup_type', 'humbucker', 20, 2, 'Humbuckers cancel the mains hum that single coils amplify at high gain.', FALSE),
    ('metal', 'bridge_type', 'fixed', 15, 3, 'A fixed bridge holds its tuning through palm-muted riffing and fast picking.', FALSE),
    ('metal', 'fret_count', '24', 10, 4, 'Twenty-four frets give two full octaves, which metal lead playing often reaches for.', FALSE),
    ('metal', 'body_material', 'mahogany', 5, 5, 'Mahogany is often said to add low-end warmth. The evidence that body wood affects the tone of a solid-body electric is contested, so this counts for very little here.', TRUE),
    ('blues', 'pickup_output', 'low', 25, 1, 'Lower-output pickups respond to how hard you pick, which is where blues dynamics come from.', FALSE),
    ('blues', 'pickup_type', 'single_coil', 20, 2, 'Single coils give the bright, glassy clean tone blues players reach for before adding any drive.', FALSE),
    ('blues', 'bridge_type',   'vintage_trem', 10, 3, 'A vintage-style tremolo lets you add gentle vibrato to a held note.', FALSE),
    ('blues', 'body_material', 'alder', 5, 4, 'Alder is traditionally linked to a balanced, bright tone. As with every body wood in a solid-body electric, the evidence is contested.', TRUE)
) AS v(genre, attr, target, weight, ord, reason, disputed)
JOIN question q ON q.code = 'S3'
JOIN option o ON o.question_id = q.question_id AND o.option_value = v.genre
JOIN attribute a ON a.code = v.attr;