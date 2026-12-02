Quick start
===========

After :doc:`../install/index`, you can start compiling weighted
finite-state transducers right away. The examples below are taken from
the test suite in ``tests/``.

Map strings with ``string_map``
-------------------------------

``pynini.string_map`` compiles a table of input/output pairs into a
transducer:

.. code-block:: python

   import pynini

   cheese2country = pynini.string_map(
       [("Red Leicester", "England"),
        ("Tilsit", "Russia"),
        ("Caerphilly", "Wales"),
        ("Bel Paese", "Italy")]).optimize()

   # Compose a string with the transducer and read the result.
   print(pynini.compose("Tilsit", cheese2country).string())
   # Russia

   # The @ operator is composition; a raw string is used as an acceptor.
   print(("Caerphilly" @ cheese2country).string())
   # Wales

Build acceptors and transducers with ``accep`` and ``cross``
------------------------------------------------------------

.. code-block:: python

   import pynini

   cheese = pynini.accep("cheese")
   reply = pynini.accep("please")

   # Cross product: maps every string of the left side to every string of
   # the right side.
   exchange = pynini.cross(cheese, reply).optimize()
   print(exchange.string())
   # please

   # Union (|), concatenation (+), and closure (* / .closure()):
   # sigstar is an acceptor matching every string of a's and b's.
   sigstar = pynini.union("a", "b").closure().optimize()
   print(("abab" @ sigstar).string())
   # abab

Context-dependent rewrite rules with ``cdrewrite``
--------------------------------------------------

The following rule turns ``b`` into ``a`` when it occurs between two
``b``'s (based on section 11.1 of Bale & Reiss, *Phonology: A Formal
Introduction*):

.. code-block:: python

   import pynini
   from pynini.lib import rewrite

   sigstar = pynini.union("a", "b").closure().optimize()
   tau = pynini.cross("b", "a")

   rule = pynini.cdrewrite(
       tau, "b", "b", sigstar, direction="ltr").optimize()

   print(rewrite.one_top_rewrite("abbbba", rule))
   # ababba

Find the best output with ``shortestpath``
------------------------------------------

.. code-block:: python

   import pynini

   hello = pynini.string_map([("hello", "world")]).optimize()
   result = pynini.shortestpath(pynini.compose("hello", hello))
   print(result.string())
   # world

Reading and writing FARs
------------------------

FST archives (FARs) store many FSTs in one file:

.. code-block:: python

   import pynini

   with pynini.Far("my.far", "w", far_type="default") as far:
       far["greeting"] = pynini.string_map([("hello", "world")]).optimize()

   with pynini.Far("my.far", "r") as far:
       fst = far["greeting"]
       print(fst.string())
       # world
