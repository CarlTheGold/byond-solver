#!/usr/bin/env python3
"""Tests for the DM parser. Run with: python3 -m unittest discover -s parser -v"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dm_parser as d  # noqa: E402

SAMPLE = os.path.join(HERE, "..", "examples", "sample_machinery.dm")


class TestLexing(unittest.TestCase):
    def test_comments_removed_strings_kept(self):
        src = 'var/x = "a // not a comment" // real comment\n/* block */ var/y = 1\n'
        clean = d.clean_source(src)
        self.assertIn('"a // not a comment"', clean)
        self.assertNotIn("real comment", clean)
        self.assertNotIn("block", clean)

    def test_line_numbers_preserved_across_block_comment(self):
        src = "/* one\ntwo\nthree */\n/obj/a\n"
        res = d.parse_text(src)
        self.assertEqual(res.types[0].line, 4)

    def test_backslash_continuation_joined(self):
        res = d.parse_text("#define MULTI(x, y) ((x) + \\\n\t(y))\n")
        self.assertEqual(res.defines[0].value, "((x) + (y))")

    def test_bracket_continuation_joined(self):
        src = "/obj/a\n\tvar/list/L = list(\n\t\t1,\n\t\t2\n\t)\n\tvar/z = 3\n"
        res = d.parse_text(src)
        names = [v.name for v in res.vars]
        self.assertEqual(names, ["L", "z"])

    def test_multiline_string(self):
        src = '/proc/f()\n\tvar/s = {"line one\nline two"}\n\treturn s\n'
        res = d.parse_text(src)
        self.assertEqual(len(res.procs), 1)
        self.assertEqual(len(res.procs[0].body), 2)
        self.assertIn("return s", res.procs[0].body[-1])


class TestStructure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = d.parse_file(SAMPLE)

    def test_types_and_parents(self):
        paths = {t.path: t.parent for t in self.res.types}
        self.assertEqual(paths["/obj/machinery/apc"], "/obj/machinery")
        self.assertEqual(paths["/obj/machinery/apc/high_capacity"], "/obj/machinery/apc")

    def test_conditional_context(self):
        debug = [t for t in self.res.types if t.path == "/obj/debug_thing"][0]
        self.assertIn("TESTING", debug.cond)

    def test_var_declared_with_type_and_modifier(self):
        held = [v for v in self.res.vars if v.name == "held_items"][0]
        self.assertEqual(held.decl_type, "list/obj/item")
        count = [v for v in self.res.vars if v.name == "count"][0]
        self.assertIn("static", count.modifiers)

    def test_overrides(self):
        pairs = {(o.owner, o.name): o.value for o in self.res.overrides}
        self.assertEqual(pairs[("/obj/machinery/apc/high_capacity", "charge")], "2000")
        self.assertEqual(pairs[("/obj/machinery/apc", "density")], "TRUE")

    def test_proc_owner_args_and_body(self):
        proc = [p for p in self.res.procs if p.name == "process_tick"][0]
        self.assertEqual(proc.owner, "/obj/machinery/apc")
        self.assertEqual(proc.args, "delta")
        self.assertEqual(proc.body[0], "if(charge > 0)")
        self.assertTrue(proc.body[1].startswith("\tcharge -= 1"))

    def test_verb_and_set_attributes(self):
        verb = [p for p in self.res.procs if p.name == "toggle_power"][0]
        self.assertTrue(verb.is_verb)
        self.assertEqual(verb.attrs["category"], '"Object"')
        self.assertEqual(verb.body, ["charge = !charge"])

    def test_return_type(self):
        fn = [p for p in self.res.procs if p.name == "global_helper"][0]
        self.assertEqual(fn.owner, "")
        self.assertEqual(fn.args, "var/x as num")

    def test_macro_block(self):
        mac = self.res.macros[0]
        self.assertEqual(mac.name, "SUBSYSTEM_DEF")
        self.assertEqual(mac.args, "air")
        self.assertEqual(mac.vars["name"], '"Air"')
        self.assertIn("fire", mac.procs)

    def test_defines(self):
        names = {x.name: x for x in self.res.defines}
        self.assertEqual(names["STATE_ON"].value, "1")
        self.assertEqual(names["MULTI"].args, "x, y")

    def test_no_issues_in_sample(self):
        self.assertEqual(self.res.issues, [])


class TestInheritance(unittest.TestCase):
    def test_ancestors_include_builtin_chain(self):
        chain = d.ancestors("/obj/machinery/apc")
        self.assertEqual(chain[:3], ["/obj/machinery/apc", "/obj/machinery", "/obj"])
        self.assertIn("/atom/movable", chain)
        self.assertIn("/atom", chain)
        self.assertEqual(chain[-1], "/datum")


class TestSpaceIndentationWarning(unittest.TestCase):
    def test_space_indent_is_reported(self):
        res = d.parse_text("/obj/a\n    var/x = 1\n")
        self.assertTrue(any("space indentation" in i for i in res.issues))


class TestRegressions(unittest.TestCase):
    def test_var_named_like_modifier(self):
        # `protected` is in VAR_MODIFIERS but is also a legal variable name
        res = d.parse_text("/datum/x\n\tvar/protected = FALSE\n")
        self.assertEqual([v.name for v in res.vars], ["protected"])
        self.assertEqual(res.issues, [])

    def test_static_modifier_still_recognized(self):
        res = d.parse_text("/datum/x\n\tvar/static/count = 0\n")
        self.assertEqual(res.vars[0].name, "count")
        self.assertIn("static", res.vars[0].modifiers)

    def test_long_list_literal_is_joined(self):
        # GLOBAL_LIST_INIT literals in tgstation run well past 60 physical lines
        body = "\n".join(f'\t\t"k{i}" = {i},' for i in range(150))
        text = "GLOBAL_LIST_INIT(big, list(\n" + body + "\n))\n/obj/after\n\tvar/x = 1\n"
        res = d.parse_text(text)
        self.assertEqual(res.issues, [])
        self.assertIn("/obj/after", [t.path for t in res.types])


class TestRawStrings(unittest.TestCase):
    """Регрессии по tgstation: сырые строки @@...@, @'...' и маркер {" внутри сырой строки."""

    def test_raw_string_with_quotes_does_not_leak(self):
        # до исправления `"` внутри @@...@ начинала строку, и весь остаток файла терялся
        src = (
            "/datum/s/stutter\n"
            "\tstutter_regex ||= regex(@@^([\\s\"'()]*)([a-z])(.*)@, \"i\")\n"
            "\n"
            "/datum/s/stutter/apply(x)\n"
            "\treturn x\n"
        )
        res = d.parse_text(src)
        self.assertEqual([t.path for t in res.types], ["/datum/s/stutter"])
        self.assertIn("apply", [p.name for p in res.procs])

    def test_brace_quote_inside_raw_string_is_not_multiline_start(self):
        # tgstation: regex(@\'...\\{\"...\\}...\', "g") - это не начало {" ... "}
        src = (
            "var/static/regex/a = new(@'\\{\"([a-z]*)\"\\}', \"g\")\n"
            "var/static/regex/b = new(@'x', \"m\")\n"
            "/obj/after\n"
        )
        res = d.parse_text(src)
        self.assertIn("/obj/after", [t.path for t in res.types])
        self.assertEqual(sorted(v.name for v in res.vars), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
