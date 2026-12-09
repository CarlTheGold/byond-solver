#!/usr/bin/env python3
"""Tests for dm_check.py (эвристическая проверка DM). Run: cd parser && python3 -m unittest test_dm_check -v

Каждый тест фиксирует случай, найденный при проверке на tgstation master (56281fc):
ложные срабатывания, которые уже исправлены, и правила, которые должны срабатывать.
"""

import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dm_check as c  # noqa: E402

OLD = (514, 1590)   # до 515
V515 = (515, 1590)
V516 = (516, 1648)
NOW = (516, 1659)   # цель tgstation


def rules(text, target=NOW, tree=None, filename="t.dm"):
    return [(i.line, i.rule) for i in c.check_text(text, filename, target, tree)]


def ids(text, target=NOW, tree=None):
    return {i.rule for i in c.check_text(text, "t.dm", target, tree)}


class TestStructure(unittest.TestCase):
    def test_unterminated_string_reported_with_line(self):
        self.assertIn((2, "S001"), rules('var/a = 1\nvar/s = "open\n'))

    def test_multiline_brace_string_ok_and_unterminated(self):
        ok = 'var/js = {"\n  line\n"}\n/obj/x\n'
        self.assertEqual(ids(ok) & {"S001", "S002", "S003"}, set())
        bad = 'var/js = {"\n  line\n'
        self.assertIn("S002", ids(bad))

    def test_brace_in_closing_marker_not_counted(self):
        # tgstation: `"}` в конце многострочной строки - не закрывающая скобка
        src = '#define js_byjax {"\n\tif(x){\n\t}\n"}\n'
        self.assertNotIn("S003", ids(src))

    def test_unmatched_brackets(self):
        self.assertIn("S003", ids("var/L = list(1, 2\n/obj/x\n\tvar/y = 1\n"))
        self.assertIn("S003", ids("proc/a()\n\tif(x))\n\t\treturn\n"))

    def test_if_endif_balance(self):
        self.assertIn("S004", ids("#if DEBUG\n/obj/x\n"))
        self.assertIn("S004", ids("#endif\n"))
        self.assertNotIn("S004", ids("#ifdef A\n/obj/x\n#else\n/obj/y\n#endif\n"))

    def test_warn_text_with_apostrophe_is_not_a_string(self):
        # tgstation: #warn Hey brother, you're running in LAG MODE.
        self.assertNotIn("S001", ids("#warn Hey brother, you're running\n/obj/x\n"))

    def test_string_continuation_with_blank_line(self):
        # tgstation: fishing_equipment.dm - `\` в конце строки, пустая строка, апостроф внутри
        src = 'var/t = "first\\\n\n\tit\'s fine"\n/obj/x\n'
        self.assertEqual(ids(src) & {"S001", "S003"}, set())

    def test_raw_strings_are_not_code(self):
        # tgstation: regex(@@^(...)@, "i") и @'...' с кавычками и скобками внутри
        src = 'var/r = regex(@@^([\\s"\'()]*)(.*)@, "i")\nvar/q = new(@\'("(x)")\', "g")\n'
        self.assertEqual(ids(src) & {"S001", "S003"}, set())


class TestConditionalBranches(unittest.TestCase):
    def test_branches_may_close_brackets_differently(self):
        # BeeStation: controllers/subsystem/time_track.dm - #ifdef / #else с разным числом ')'
        src = ("proc/a()\n"
               "\treturn list(\n"
               "#ifdef PROFILE\n"
               "\t\t1 + x\n"
               "#else\n"
               "\t\t2)\n"
               "#endif\n"
               "\t)\n")
        self.assertNotIn("S003", ids(src))

    def test_real_mismatch_inside_branch_still_reported(self):
        src = "#ifdef A\nvar/x = list(1\n#endif\n"
        self.assertIn("S003", ids(src))


class TestRawStringDelimiters(unittest.TestCase):
    def test_slash_delimited_raw_string(self):
        # Baystation12: code/modules/admin/verbs/player_list.dm:7 - regex(@/['\"\\<>]/, "g")
        src = 'var/regex/strip = regex(@/[\'"\\\\<>]/, "g")\n/obj/after\n'
        self.assertEqual(ids(src) & {"S001", "S003"}, set())

    def test_comment_after_raw_string_line_is_clean(self):
        # Baystation12: browserOutput.dm:223 и строка 260 после неё
        src = ("var/regex/i = new(@/<IMG CLASS=icon SRC=(\\[[^]]+])(?: ICONSTATE='([^']+)')?>/, \"g\")\n"
               "if(!C.chatOutput) // A player who hasn't updated his skin file.\n"
               "\treturn\n")
        self.assertEqual(ids(src) & {"S001", "S003"}, set())


class TestVersionGates(unittest.TestCase):
    def test_double_colon_needs_515(self):
        self.assertIn("V001", ids("var/x = a :: b\n", OLD))
        self.assertNotIn("V001", ids("var/x = a :: b\n", V515))

    def test_sign_needs_516_1648(self):
        self.assertIn("V012", ids("x = sign(-1)\n", V515))
        self.assertNotIn("V012", ids("x = sign(-1)\n", V516))

    def test_user_defined_proc_with_builtin_name_is_not_flagged(self):
        src = "proc/sign(x)\n\treturn x\n\n/proc/f()\n\tsign(1)\n"
        self.assertNotIn("V012", ids(src, OLD))

    def test_call_ext_needs_515(self):
        self.assertIn("V010", ids('x = call_ext("a.so", "f")(1)\n', OLD))

    def test_nameof_and_pragma(self):
        self.assertIn("V003", ids("x = nameof(/proc/foo)\n", OLD))
        self.assertIn("V006", ids("#pragma multiple\n", OLD))


class TestRemovedAndNonexistent(unittest.TestCase):
    def test_call_with_library_is_removed_in_515(self):
        src = 'x = call("libfoo.so", "fn")(1)\n'
        self.assertIn("V026", ids(src, V515))
        self.assertNotIn("V026", ids(src, OLD))

    def test_call_with_library_is_warning_not_error(self):
        # docs/07 §2.1: call() с библиотекой даёт предупреждение компилятора (deprecated), код собирается.
        src = 'x = call(\"libfoo.so\", \"fn\")(1)\n'
        levels = {i.level for i in c.check_text(src, "t.dm", V515, None) if i.rule == "V026"}
        self.assertEqual(levels, {"WARNING"})

    def test_call_proc_by_path_is_not_a_library(self):
        # tgstation: callproc.dm - call("/proc/[procname]")(args) - вызов proc, не библиотека
        self.assertNotIn("V026", ids('x = call("/proc/[procname]")(arglist(a))\n', V515))

    def test_call_with_variable_owner_is_not_library(self):
        # tgstation: callbacks.dm - call(0 || proc_owner, proc_path)(...)
        self.assertNotIn("V026", ids("call(0 || proc_owner, proc_path)(args)\n", V515))

    def test_static_var_with_src_is_error_since_515(self):
        self.assertIn("V030", ids("/obj/x\n\tvar/static/list/c = list(src)\n", V515))
        self.assertNotIn("V030", ids("/obj/x\n\tvar/static/list/c = list(src)\n", OLD))

    def test_nameof_static_with_src_is_allowed(self):
        # tgstation: var/static/list/banned_edits = list(NAMEOF_STATIC(src, name))
        src = "/obj/x\n\tvar/static/list/b = list(NAMEOF_STATIC(src, name))\n"
        self.assertNotIn("V030", ids(src, NOW))

    def test_nonexistent_identifiers(self):
        self.assertIn("N001", ids("x = ALL_DIRS\n"))
        self.assertIn("N001", ids("x = TURN_LEFT\n"))
        # CLONER_* - другой макрос, а не CLONE
        self.assertNotIn("N001", ids("x = CLONER_FAILURE_RARE\n"))

    def test_defined_identifier_is_not_flagged(self):
        self.assertNotIn("N001", ids("#define ALL_DIRS 15\nx = ALL_DIRS\n"))


class TestStyle(unittest.TestCase):
    def test_walk_flagged_but_walk_to_is_not(self):
        self.assertIn("W001", ids("walk(src, 0)\n"))
        self.assertNotIn("W001", ids("walk_to(src, trg)\n"))

    def test_one_line_if_return(self):
        self.assertIn("T001", ids("proc/a(x)\n\tif(!x) return\n"))

    def test_space_indentation(self):
        self.assertIn("T002", ids("proc/a()\n    return 1\n"))
        self.assertNotIn("T002", ids("proc/a()\n\treturn 1\n"))

    def test_usr_in_proc_info_but_not_in_verb(self):
        self.assertIn("I002", ids("proc/a()\n\tusr << 1\n"))
        self.assertNotIn("I002", ids("verb/a()\n\tusr << 1\n"))


class TestTypePaths(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        with open(os.path.join(self.tmp, "types.dm"), "w", encoding="utf-8") as fh:
            fh.write(
                "/obj/item/tool\n"
                "\tvar/x = 1\n"
                "/datum/hud/blob/proc_only/initialize()\n"       # тип создан только объявлением proc
                "/datum/admin_verb/##verb_name/__check()\n"       # #define - см. ниже
            )
        with open(os.path.join(self.tmp, "macros.dm"), "w", encoding="utf-8") as fh:
            fh.write(
                "#define SUBSYSTEM_DEF(X) GLOBAL_REAL(SS##X, /datum/controller/subsystem/##X)\n"
                "#define ADMIN_VERB_INNER(verb_path_name, perm) /datum/admin_verb/##verb_path_name/__do(perm)\n"
                "#define ADMIN_VERB(verb_path_name, perm, name) \\\n"
                "\tADMIN_VERB_INNER(verb_path_name, perm)\n"
                "#define MAPPING_DIRECTIONAL_HELPERS(path, offset) ##path/directional {\\\n"
                "\tdir = 1\n"
                "}\n"
                "SUBSYSTEM_DEF(mapping)\n"
                "ADMIN_VERB(admin_ghost, R_ADMIN, \"AGhost\")\n"
                "MAPPING_DIRECTIONAL_HELPERS(/obj/machinery/door/window/left, 0)\n"
            )
        self.tree = c.build_tree_index(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_undefined_type_is_warning_with_line(self):
        out = c.check_text("var/x = new /obj/nonexistent_thing()\n", "t.dm", NOW, self.tree)
        self.assertIn(("TP001", "WARNING"), [(i.rule, i.level) for i in out])

    def test_implicit_type_from_proc_declaration(self):
        self.assertIn("/datum/hud/blob/proc_only", self.tree.types)
        self.assertNotIn("TP001", ids("x = /datum/hud/blob/proc_only\n", NOW, self.tree))

    def test_macro_generated_types(self):
        self.assertIn("/datum/controller/subsystem/mapping", self.tree.types)     # SUBSYSTEM_DEF(mapping)
        self.assertIn("/datum/admin_verb/admin_ghost", self.tree.types)           # через два уровня макросов
        self.assertIn("/obj/machinery/door/window/left", self.tree.types)         # ##path/directional

    def test_division_is_not_a_path(self):
        self.assertNotIn("TP001", ids("x = (STANDARD_CELL_CHARGE /severity) * 2\n", NOW, self.tree))

    def test_var_declaration_and_proc_parameter_types_are_hints(self):
        self.assertNotIn("TP001", ids("var /obj/nope/x = null\n", NOW, self.tree))
        self.assertNotIn("TP001", ids("/obj/item/tool/use(/obj/nope/y)\n", NOW, self.tree))

    def test_without_tree_no_type_check(self):
        self.assertNotIn("TP001", ids("x = /obj/nonexistent_thing\n", NOW, None))

    def test_macro_body_paths_are_not_checked(self):
        self.assertNotIn("TP001", ids("#define X /obj/nope/##Y\n", NOW, self.tree))


class TestImplicitTypes(unittest.TestCase):
    """DM создаёт тип неявно, если путь встречается без отдельного заголовка (tg и Baystation12 компилируются)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        with open(os.path.join(self.tmp, "a.dm"), "w", encoding="utf-8") as fh:
            fh.write(
                "/datum/player_info/var/author\n"                                  # var -> /datum/player_info
                "/datum/say_list/malf/speak = list(\"x\")\n"                      # override -> /datum/say_list/malf
                "/obj/machinery/panel/attack_ai/(mob/user as mob)\n"              # proc -> /obj/machinery/panel
                "\treturn\n"
                "/datum/proc_only/proc/run()\n"                                    # proc/ -> /datum/proc_only
            )
        self.tree = c.build_tree_index(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_owners_become_known_types(self):
        for t in ("/datum/player_info", "/datum/say_list/malf", "/obj/machinery/panel", "/datum/proc_only"):
            self.assertIn(t, self.tree.types, t)

    def test_proc_name_is_not_a_type(self):
        self.assertNotIn("/obj/machinery/panel/attack_ai", self.tree.types)

    def test_undefined_owner_still_undefined(self):
        self.assertNotIn("/datum/never_declared", self.tree.types)

    def test_plain_parameter_substitution_macro(self):
        # Baystation12: #define PRODUCE_SEED(PATH, NAME) .../grown/PATH/plantname ; PRODUCE_SEED(ambrosia/deus, ...)
        with open(os.path.join(self.tmp, "seed.dm"), "w", encoding="utf-8") as fh:
            fh.write("#define PRODUCE_SEED(PATH, NAME) \\\n/obj/item/food/grown/PATH/plantname = NAME\n"
                     "PRODUCE_SEED(ambrosia/deus, \"x\")\n")
        tree = c.build_tree_index(self.tmp)
        self.assertIn("/obj/item/food/grown/ambrosia/deus", tree.types)

    def test_proc_declaration_with_space_before_paren(self):
        # Baystation12: /datum/effect/reagents_explosion/set_up (amt, loc, ...)
        with open(os.path.join(self.tmp, "sp.dm"), "w", encoding="utf-8") as fh:
            fh.write("/datum/effect/boom/set_up (amt, loc)\n\treturn\n")
        tree = c.build_tree_index(self.tmp)
        self.assertIn("/datum/effect/boom", tree.types)
        self.assertNotIn("TP001", [i.rule for i in c.check_text(
            "/datum/effect/boom/set_up (amt, loc)\n", "t.dm", NOW, tree)])

    def test_builtin_mutable_appearance(self):
        self.assertNotIn("TP001", ids("var/mutable_appearance/m = new /mutable_appearance(x)\n", NOW, self.tree))


class TestTargets(unittest.TestCase):
    def test_parse_target(self):
        self.assertEqual(c.parse_target("516.1659"), (516, 1659))
        self.assertEqual(c.parse_target("516"), (516, 0))
        with self.assertRaises(ValueError):
            c.parse_target("abc")

    def test_error_only_below_version(self):
        self.assertEqual(ids("x = a :: b\n", (514, 1)) & {"V001"}, {"V001"})
        self.assertEqual(ids("x = a :: b\n", (515, 1590)) & {"V001"}, set())

    def test_rules_catalog_has_every_emitted_rule(self):
        emitted = {"S001", "S002", "S003", "S004", "V001", "V012", "V026", "V030", "W001",
                   "T001", "T002", "I002", "N001", "TP001", "W003", "I001"}
        self.assertLessEqual(emitted, set(c.RULE_TABLES))
        for rid, r in c.RULE_TABLES.items():
            self.assertTrue(r.ref, rid)


class TestNoFalsePositivesOnPlainCode(unittest.TestCase):
    def test_sample_example_is_clean_at_current_target(self):
        path = os.path.join(HERE, "..", "examples", "sample_machinery.dm")
        with open(path, encoding="utf-8") as fh:
            out = c.check_text(fh.read(), path, NOW)
        errors = [i for i in out if i.level == "ERROR"]
        self.assertEqual(errors, [], [(i.line, i.rule, i.message) for i in errors])


if __name__ == "__main__":
    unittest.main()
