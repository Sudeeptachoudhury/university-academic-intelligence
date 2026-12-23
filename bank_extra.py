"""Assistant-drafted questions for Database Management Systems (20 more per topic).
They are loaded as UNAPPROVED drafts: an admin must review and approve them (Review tab) before they reach tests."""
import zlib
from random import Random
from bank import b, x


def mc(d, t, right, wrong, e=""):
    o = [right] + list(wrong); Random(zlib.crc32(t.encode())).shuffle(o)
    return ("mcq", d, t, o, "ABCD"[o.index(right)], e)


BANK_EXTRA = {"Database Management Systems": {
 "Normalization": [
  mc(1, "Which of these is a symptom of poor database design?", "Update anomalies", ["Faster queries", "Smaller backups", "Stronger encryption"]),
  mc(1, "A candidate key is", "A minimal set of attributes that uniquely identifies a row", ["Any column with a unique name", "A foreign key", "A column that allows NULL"]),
  mc(2, "A prime attribute is one that", "Belongs to at least one candidate key", ["Is always numeric", "Is the longest column", "Has no dependencies"]),
  mc(2, "A functional dependency X→Y means", "Each X value determines exactly one Y value", ["X and Y are always equal", "Y determines X", "X is a key of another table"]),
  mc(2, "Which normal form deals with multivalued dependencies?", "4NF", ["2NF", "3NF", "BCNF"]),
  mc(3, "A 1NF table whose candidate keys are all single attributes is at least in", "2NF", ["3NF", "BCNF", "5NF"], "Partial dependencies need a composite key."),
  mc(3, "3NF allows an FD X→A even if X is not a super key, provided A is", "A prime attribute", ["A foreign key", "NULL", "Numeric"]),
  mc(3, "Denormalization is mainly done to", "Speed up reads with controlled redundancy", ["Remove all keys", "Guarantee BCNF", "Eliminate NULLs"]),
  mc(3, "Which functional dependency is trivial?", "{A,B} → A", ["A → B", "A → C", "B → {A,B,C}"]),
  mc(4, "R(A,B,C,D) with key A and FDs A→B, B→C, C→D. The highest normal form is", "2NF", ["1NF", "3NF", "BCNF"], "No partial dependency, but transitive ones exist."),
  mc(4, "The rule 'if X→Y then XZ→YZ' is called", "Augmentation", ["Reflexivity", "Transitivity", "Union"]),
  mc(4, "The closure X+ of an attribute set X is", "All attributes functionally determined by X", ["All candidate keys of the relation", "All tuples containing X", "Only X itself"]),
  mc(5, "R(A,B,C) has FDs A→B and B→C. How many candidate keys does it have?", "1", ["2", "3", "0"], "Only A determines everything."),
  b(1, "A column that uniquely identifies each row is the ____ key.", ["primary"]),
  b(2, "The set of all attributes determined by X is called the ____ of X.", ["closure"]),
  b(3, "In a ____ dependency, a non-key attribute depends on part of a composite key.", ["partial"]),
  b(4, "A BCNF relation with multivalued dependencies may still violate ____ (give the normal form).", ["4nf", "fourth normal form"]),
  x(2, [["Primary key", "Uniquely identifies rows"], ["Foreign key", "References another table"], ["Candidate key", "Minimal unique attribute set"], ["Super key", "Any set that uniquely identifies"]]),
  x(3, [["Reflexivity", "If Y ⊆ X then X→Y"], ["Augmentation", "If X→Y then XZ→YZ"], ["Transitivity", "If X→Y and Y→Z then X→Z"], ["Union", "If X→Y and X→Z then X→YZ"]]),
  x(4, [["1NF", "Remove repeating groups"], ["2NF", "Remove partial dependencies"], ["3NF", "Remove transitive dependencies"], ["4NF", "Remove multivalued dependencies"]])],
 "Transactions": [
  mc(1, "A transaction is", "A logical unit of work", ["A database table", "A database user", "A backup file"]),
  mc(1, "ROLLBACK", "Undoes uncommitted changes", ["Saves all changes", "Deletes the table", "Creates an index"]),
  mc(2, "Which property ensures a committed transaction survives a crash?", "Durability", ["Atomicity", "Consistency", "Isolation"]),
  mc(2, "Write-ahead logging means", "Log records reach disk before the data change", ["Data is written before logging", "Logs are never written", "Only reads are logged"]),
  mc(2, "A schedule equivalent to some serial schedule is", "Serializable", ["Cascading", "Deadlocked", "Non-recoverable"]),
  mc(3, "The two phases of two-phase locking are", "Growing and shrinking", ["Reading and writing", "Prepare and commit", "Lock and sleep"]),
  mc(3, "Cascading rollback happens when", "A transaction read uncommitted data that is later rolled back", ["Two transactions deadlock", "The disk fails", "The log is full"]),
  mc(3, "Which lock allows many readers but no writer?", "Shared lock", ["Exclusive lock", "No lock", "Write lock"]),
  mc(3, "Strict 2PL holds exclusive locks until", "The transaction commits or aborts", ["The next read", "A timeout", "The server restarts"]),
  mc(4, "Timestamp ordering avoids deadlocks because", "It uses no locks", ["It never aborts", "It uses more locks", "It runs serially"]),
  mc(4, "Which level (per the SQL standard) allows phantoms but not non-repeatable reads?", "Repeatable Read", ["Read Uncommitted", "Read Committed", "Serializable"]),
  mc(4, "Deadlocks can be detected using", "A wait-for graph", ["A B-tree", "A hash index", "A view"]),
  mc(5, "A schedule is conflict serializable if its precedence graph is", "Acyclic", ["Cyclic", "Complete", "Empty only"]),
  b(2, "The SQL command that sets a point to partially roll back to is ____.", ["savepoint"]),
  b(2, "The 'C' in ACID stands for ____.", ["consistency"]),
  b(3, "A lock that blocks both readers and writers is an ____ lock.", ["exclusive"]),
  b(4, "A wait-for graph that contains a ____ indicates a deadlock.", ["cycle"]),
  x(2, [["COMMIT", "Make changes permanent"], ["ROLLBACK", "Undo changes"], ["SAVEPOINT", "Partial rollback marker"], ["BEGIN", "Start a transaction"]]),
  x(3, [["Shared lock", "Allows concurrent reads"], ["Exclusive lock", "Single writer"], ["Wait-for graph", "Deadlock detection"], ["Timeout", "Deadlock breaking"]]),
  x(4, [["Read Uncommitted", "Allows dirty reads"], ["Read Committed", "Prevents dirty reads"], ["Repeatable Read", "Prevents non-repeatable reads"], ["Serializable", "Prevents phantoms too"]])],
 "SQL Joins": [
  mc(1, "Which clause filters rows after a join is formed?", "WHERE", ["FROM", "JOIN", "ORDER BY"]),
  mc(1, "Which join keeps all rows of the right table?", "RIGHT JOIN", ["LEFT JOIN", "INNER JOIN", "CROSS JOIN"]),
  mc(2, "A CROSS JOIN with no condition produces", "A Cartesian product", ["Only matching rows", "No rows", "An error"]),
  mc(2, "NATURAL JOIN joins tables on", "All columns with the same name", ["The primary key only", "Row position", "Foreign keys only"]),
  mc(2, "Which operator stacks results of two SELECTs and removes duplicates?", "UNION", ["JOIN", "UNION ALL", "INTERSECT"]),
  mc(3, "JOIN ... USING(id) requires", "A column named id in both tables", ["Primary keys on both", "Equal row counts", "No other columns"]),
  mc(3, "A has 5 rows, B has 3 and every B row matches exactly one A row. INNER JOIN returns", "3 rows", ["5 rows", "8 rows", "15 rows"]),
  mc(3, "Which join can show NULLs for columns of BOTH tables?", "FULL OUTER JOIN", ["INNER JOIN", "CROSS JOIN", "NATURAL JOIN"]),
  mc(3, "Putting a right-table condition (b.x = 1) in the WHERE of a LEFT JOIN effectively makes it", "An inner join", ["A cross join", "A full join", "A union"]),
  mc(4, "Which pattern finds rows of A that have no match in B?", "LEFT JOIN ... WHERE b.key IS NULL", ["INNER JOIN ... WHERE b.key IS NULL", "CROSS JOIN", "UNION"]),
  mc(4, "At least how many join conditions does a connected 3-table inner join need?", "2", ["1", "3", "4"]),
  mc(4, "In INNER JOIN ON a.id = b.id, rows where a.id is NULL", "Never match", ["Match other NULLs", "Match zero", "Cause an error"]),
  mc(5, "Key 1 appears twice in A and three times in B. An inner join on the key returns how many rows for key 1?", "6", ["5", "3", "2"]),
  b(1, "The keyword that combines rows of two tables on a related column is ____.", ["join"]),
  b(2, "A LEFT JOIN is also called a LEFT ____ JOIN.", ["outer"]),
  b(3, "To remove duplicate rows from a SELECT you add ____.", ["distinct"]),
  b(4, "A self join needs table ____ to tell the two copies apart.", ["alias", "aliases"]),
  x(2, [["RIGHT JOIN", "All right rows plus matches"], ["INNER JOIN", "Matching rows only"], ["UNION", "Stacks results, removes duplicates"], ["UNION ALL", "Stacks results, keeps duplicates"]]),
  x(3, [["ON", "Join condition"], ["WHERE", "Row filter after joining"], ["GROUP BY", "Aggregates rows"], ["HAVING", "Filters groups"]]),
  x(4, [["Customers with no orders", "LEFT JOIN + IS NULL"], ["All pairs of two lists", "CROSS JOIN"], ["Employee and their manager", "SELF JOIN"], ["Rows present in both tables", "INNER JOIN"]])]}}
