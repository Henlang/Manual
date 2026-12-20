# Hen's Grammar

The whole syntax of Hen, as the compiler reads it: the grammar from which
the [Algodal Parser Machine](https://algodal.github.io/Algodal_Parser_Machine_Manual/)
generates henc's parser ([How Hen Is Made](how_hen_is_made.md)).

{download}`Download hen.apm <grammar/hen.apm>`

Lines starting `# @diag` belong to the second form of the grammar, used
only to explain a file that does not parse. Where the grammar and the rest
of this manual seem to differ, the manual describes the language; please
[report it](reporting_problems.md).

```{literalinclude} grammar/hen.apm
:language: text
```
