// 静态校验：国防政府战时阶段与「战争棋局」。
// 运行：node tools/validate_national_defense_war.js
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const files = {
	ideas: "common/ideas/AOR_GER_national_defense_war.txt",
	effects: "common/scripted_effects/AOR_GER_national_defense_war.txt",
	onActions: "common/on_actions/AOR_GER_national_defense_war.txt",
	events: "events/AOR_GER_national_defense_war.txt",
	zhIdeas: "localisation/simp_chinese/ideas/AOR_GER_national_defense_war_l_simp_chinese.yml",
	zhEvents: "localisation/simp_chinese/events/AOR_GER_national_defense_war_l_simp_chinese.yml",
	en: "localisation/english/AOR_GER_national_defense_war_l_english.yml"
};

function readBuffer(relativePath) {
	return fs.readFileSync(path.join(root, relativePath));
}

function readText(relativePath) {
	const buffer = readBuffer(relativePath);
	const start = buffer[0] === 0xef && buffer[1] === 0xbb && buffer[2] === 0xbf ? 3 : 0;
	return new TextDecoder("utf-8", { fatal: true }).decode(buffer.subarray(start));
}

function stripComments(text) {
	return text.split(/\r?\n/).map((line) => line.replace(/#.*$/, "")).join("\n");
}

function balancedBlock(text, openBraceIndex) {
	let depth = 0;
	for (let i = openBraceIndex; i < text.length; i += 1) {
		if (text[i] === "{") depth += 1;
		if (text[i] === "}") {
			depth -= 1;
			if (depth === 0) return text.slice(openBraceIndex, i + 1);
		}
	}
	throw new Error("Unbalanced braces");
}

function checkBraceBalance(relativePath) {
	let depth = 0;
	for (const char of stripComments(readText(relativePath))) {
		if (char === "{") depth += 1;
		if (char === "}") {
			depth -= 1;
			assert.ok(depth >= 0, `${relativePath}: unexpected closing brace`);
		}
	}
	assert.equal(depth, 0, `${relativePath}: unbalanced braces`);
}

const expectedModifiers = {
	AOR_GER_national_defense_war_fever: {
		army_attack_factor: 0.05, max_planning: 0.05, planning_speed: 0.05
	},
	AOR_GER_national_defense_war_steady_advance: {
		army_defence_factor: 0.05, army_org_factor: 0.05, max_planning: 0.05
	},
	AOR_GER_national_defense_war_will_supreme: {
		army_org_factor: 0.05
	},
	AOR_GER_national_defense_war_hearts_waver: {
		army_defence_factor: -0.05
	},
	AOR_GER_national_defense_war_why_fight: {
		army_defence_factor: -0.05, army_org_regain: -0.05, land_reinforce_rate: -0.05
	},
	AOR_GER_national_defense_war_for_germany: {
		army_org_factor: 0.05, army_defence_factor: 0.05
	},
	AOR_GER_war_chessboard_opening: {
		army_attack_factor: 0.05, army_org_regain: -0.05
	},
	AOR_GER_war_chessboard_midgame: {
		army_org_factor: 0.05, army_defence_factor: 0.025
	},
	AOR_GER_war_chessboard_endgame: {
		army_org_factor: 0.10, breakthrough_factor: 0.05, combat_width_factor: -0.05
	}
};

function parseIdeaModifiers(ideaText) {
	const key = /modifier\s*=\s*\{/.exec(ideaText);
	assert.ok(key, "idea has no modifier block");
	const block = balancedBlock(ideaText, key.index + key[0].length - 1);
	const result = {};
	for (const match of block.matchAll(/\b([a-z_]+)\s*=\s*(-?[0-9.]+)\b/g)) {
		result[match[1]] = Number(match[2]);
	}
	return result;
}

function validateIdeas() {
	const stripped = stripComments(readText(files.ideas));
	for (const ideaId of Object.keys(expectedModifiers)) {
		const start = new RegExp(`\\b${ideaId}\\s*=\\s*\\{`, "g").exec(stripped);
		assert.ok(start, `missing idea ${ideaId}`);
		const block = balancedBlock(stripped, start.index + start[0].length - 1);
		assert.deepEqual(parseIdeaModifiers(block), expectedModifiers[ideaId], `${ideaId} modifiers`);
		assert.match(block, /removal_cost\s*=\s*-1/);
		const picture = /picture\s*=\s*([A-Za-z0-9_]+)/.exec(block);
		assert.ok(picture, `${ideaId} has no picture`);
		const gfx = fs.readFileSync(path.join(root, "interface/ideas.gfx"), "utf8");
		assert.ok(gfx.includes(`name = "GFX_idea_${picture[1]}"`), `${ideaId}: missing sprite ${picture[1]}`);
	}
}

function validateUniqueIdeaIds() {
	const ideaDir = path.join(root, "common/ideas");
	for (const file of fs.readdirSync(ideaDir).filter((name) => name.endsWith(".txt"))) {
		if (file === path.basename(files.ideas)) continue;
		const text = fs.readFileSync(path.join(ideaDir, file), "utf8");
		for (const id of Object.keys(expectedModifiers)) {
			assert.ok(!new RegExp(`\\b${id}\\b`).test(text), `duplicate idea ${id} in ${file}`);
		}
	}
}

function validateEffectsAndOnActions() {
	const effects = stripComments(readText(files.effects));
	const onActions = stripComments(readText(files.onActions));
	for (const effect of [
		"AOR_GER_establish_national_defense_government",
		"AOR_GER_national_defense_war_begin",
		"AOR_GER_war_chessboard_begin"
	]) {
		assert.match(effects, new RegExp(`^${effect}\\s*=\\s*\\{`, "m"), `missing effect ${effect}`);
	}
	assert.match(onActions, /on_war\s*=\s*\{/);
	assert.match(onActions, /original_tag\s*=\s*GER/);
	assert.match(onActions, /has_country_flag\s*=\s*AOR_GER_national_defense_government/);
	assert.match(onActions, /AOR_GER_national_defense_war_begin\s*=\s*yes/);

	const warBegin = balancedBlock(effects, effects.indexOf("{", effects.indexOf("AOR_GER_national_defense_war_begin")));
	assert.match(warBegin, /add_ideas\s*=\s*AOR_GER_national_defense_war_fever/);
	assert.match(warBegin, /AOR_GER_national_defense_war\.1\s+days\s*=\s*30/);
	assert.match(warBegin, /AOR_GER_war_chessboard_begin\s*=\s*yes/);
	const chessBegin = balancedBlock(effects, effects.indexOf("{", effects.indexOf("AOR_GER_war_chessboard_begin")));
	assert.match(chessBegin, /add_ideas\s*=\s*AOR_GER_war_chessboard_opening/);
	assert.match(chessBegin, /AOR_GER_national_defense_war\.6\s+days\s*=\s*120/);
}

function validateEvents() {
	const text = stripComments(readText(files.events));
	const events = new Map();
	// 只解析顶格的完整事件；缩进的 country_event 是事件内排期。
	for (const match of text.matchAll(/^country_event\s*=\s*\{/gm)) {
		const block = balancedBlock(text, match.index + match[0].length - 1);
		const id = /id\s*=\s*AOR_GER_national_defense_war\.(\d+)/.exec(block);
		assert.ok(id, "country event without expected id");
		assert.ok(!events.has(id[1]), `duplicate event .${id[1]}`);
		events.set(id[1], block);
		assert.match(block, /\bhidden\s*=\s*yes/, `event .${id[1]} must be hidden`);
		assert.match(block, /\bis_triggered_only\s*=\s*yes/, `event .${id[1]} must be triggered only`);
		assert.match(block, /title\s*=\s*AOR_GER_national_defense_war\.hidden_title/);
		assert.match(block, /desc\s*=\s*AOR_GER_national_defense_war\.hidden_desc/);
		assert.match(block, /name\s*=\s*AOR_GER_national_defense_war\.hidden_option/);
	}
	assert.deepEqual([...events.keys()].sort(), ["1", "2", "3", "4", "5", "6", "7"]);

	const expectedStages = [
		["1", "fever", "steady_advance", 60, "2"],
		["2", "steady_advance", "will_supreme", 90, "3"],
		["3", "will_supreme", "hearts_waver", 60, "4"],
		["4", "hearts_waver", "why_fight", 60, "5"],
		["5", "why_fight", "for_germany", null, null],
		["6", "war_chessboard_opening", "war_chessboard_midgame", 120, "7"],
		["7", "war_chessboard_midgame", "war_chessboard_endgame", null, null]
	];
	for (const [eventNo, from, to, nextDays, nextEvent] of expectedStages) {
		const block = events.get(eventNo);
		assert.match(block, new RegExp(`has_idea\\s*=\\s*AOR_GER_(?:national_defense_war_)?${from}\\b`));
		assert.match(block, new RegExp(`remove_idea\\s*=\\s*AOR_GER_(?:national_defense_war_)?${from}\\b`));
		assert.match(block, new RegExp(`add_idea\\s*=\\s*AOR_GER_(?:national_defense_war_)?${to}\\b`));
		if (nextDays === null) {
			assert.ok(!/days\s*=/.test(block), `event .${eventNo} must not schedule another stage`);
		} else {
			assert.match(block, new RegExp(`AOR_GER_national_defense_war\\.${nextEvent}\\s+days\\s*=\\s*${nextDays}\\b`));
		}
	}
	assert.match(events.get("5"), /set_country_flag\s*=\s*AOR_GER_schleicher_in_power/);
}

function parseLoc(relativePath) {
	const buffer = readBuffer(relativePath);
	assert.deepEqual([...buffer.subarray(0, 3)], [0xef, 0xbb, 0xbf], `${relativePath}: missing UTF-8 BOM`);
	const entries = new Map();
	for (const line of readText(relativePath).split(/\r?\n/)) {
		const match = /^\s*([A-Za-z0-9_.]+):0\s+"(.*)"\s*$/.exec(line);
		if (match) {
			assert.ok(!entries.has(match[1]), `${relativePath}: duplicate loc key ${match[1]}`);
			entries.set(match[1], match[2]);
		}
	}
	return entries;
}

function validateLocalisation() {
	const zhIdeas = parseLoc(files.zhIdeas);
	const zhEvents = parseLoc(files.zhEvents);
	const en = parseLoc(files.en);
	const expectedNames = [
		"AOR_GER_national_defense_war_fever", "AOR_GER_national_defense_war_steady_advance",
		"AOR_GER_national_defense_war_will_supreme", "AOR_GER_national_defense_war_hearts_waver",
		"AOR_GER_national_defense_war_why_fight", "AOR_GER_national_defense_war_for_germany",
		"AOR_GER_war_chessboard_opening", "AOR_GER_war_chessboard_midgame", "AOR_GER_war_chessboard_endgame"
	];
	for (const id of expectedNames) {
		assert.ok(zhIdeas.has(id) && zhIdeas.get(id).length > 0, `missing zh idea name ${id}`);
		assert.ok(zhIdeas.has(`${id}_desc`) && zhIdeas.get(`${id}_desc`).length > 0, `missing zh idea desc ${id}`);
		assert.ok(en.has(id) && en.get(id).length > 0, `missing en idea name ${id}`);
		assert.ok(en.has(`${id}_desc`) && en.get(`${id}_desc`).length > 0, `missing en idea desc ${id}`);
	}
	assert.equal(zhIdeas.get("AOR_GER_national_defense_war_fever"), "激战正酣");
	assert.equal(zhIdeas.get("AOR_GER_national_defense_war_steady_advance"), "稳步推进");
	assert.equal(zhIdeas.get("AOR_GER_national_defense_war_will_supreme"), "意志至上");
	assert.equal(zhIdeas.get("AOR_GER_national_defense_war_hearts_waver"), "人心思变");
	assert.equal(zhIdeas.get("AOR_GER_national_defense_war_why_fight"), "为何而战？");
	assert.equal(zhIdeas.get("AOR_GER_national_defense_war_for_germany"), "为了德意志");
	assert.equal(zhIdeas.get("AOR_GER_war_chessboard_opening"), "战争棋局");
	assert.equal(zhIdeas.get("AOR_GER_war_chessboard_midgame"), "战争棋局");
	assert.equal(zhIdeas.get("AOR_GER_war_chessboard_endgame"), "战争棋局");
	for (const key of ["hidden_title", "hidden_desc", "hidden_option"]) {
		const fullKey = `AOR_GER_national_defense_war.${key}`;
		assert.ok(zhEvents.has(fullKey), `missing zh event loc ${fullKey}`);
		assert.ok(en.has(fullKey), `missing en event loc ${fullKey}`);
	}
	for (const [key, value] of en) {
		assert.ok(!/[\u3400-\u9fff]/.test(value), `Chinese text in English loc ${key}`);
	}
}

for (const file of [files.ideas, files.effects, files.onActions, files.events]) {
	checkBraceBalance(file);
}
validateIdeas();
validateUniqueIdeaIds();
validateEffectsAndOnActions();
validateEvents();
validateLocalisation();

console.log("PASS: 9 spirits, 7 hidden transition events, both timelines and localisation verified.");
