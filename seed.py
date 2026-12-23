<<<<<<< HEAD
import json
from bank import BANK
from bank_extra import BANK_EXTRA
from models import Question

CATALOG = BANK  # subject -> topic -> questions (used for the sample profile)


def _add(db, subj, topic, q, verified, source):
    kind, d, *r = q
    base = dict(subject_name=subj, topic_name=topic, difficulty=d, qtype=kind, source=source, verified=verified)
    if kind == "mcq":
        t, o, a, e = r
        db.add(Question(text=t, option_a=o[0], option_b=o[1], option_c=o[2], option_d=o[3], answer=a, explanation=e, **base))
    elif kind == "blank":
        t, a, e = r
        db.add(Question(text=t, answer="-", extra=json.dumps({"answers": a}), explanation=e, **base))
    else:
        p, e = r
        db.add(Question(text="Match the following", answer="-", extra=json.dumps({"pairs": p}), explanation=e, **base))


def seed_questions(db):
    db.query(Question).filter(Question.difficulty.is_(None), Question.verified.is_(True)).delete()  # legacy v1 rows
    db.commit()
    if not db.query(Question).filter(Question.source == "seed").count():
        for subj, topics in BANK.items():
            for topic, qs in topics.items():
                for q in qs:
                    _add(db, subj, topic, q, True, "seed")
    if not db.query(Question).filter(Question.source == "draft").count():  # drafts need admin approval
        for subj, topics in BANK_EXTRA.items():
            for topic, qs in topics.items():
                for q in qs:
                    _add(db, subj, topic, q, False, "draft")
=======
from models import Question

# subject -> topic -> [(question, A, B, C, D, answer, explanation)]
CATALOG = {
 "Database Management Systems": {
  "Normalization": [
   ("A relation is in 3NF if it is in 2NF and has no ...", "Partial dependency", "Transitive dependency of a non-prime attribute", "Multivalued dependency", "Join dependency", "B", "3NF removes transitive dependencies of non-prime attributes on the key."),
   ("Which normal form removes partial dependencies?", "1NF", "2NF", "3NF", "BCNF", "B", "2NF requires every non-prime attribute to depend on the whole candidate key.")],
  "Transactions": [
   ("The 'I' in ACID stands for", "Integrity", "Isolation", "Idempotency", "Indexing", "B", "ACID = Atomicity, Consistency, Isolation, Durability."),
   ("Reading uncommitted data of another transaction is called", "Dirty read", "Lost update", "Phantom read", "Deadlock", "A", "A dirty read sees changes that may later be rolled back.")],
  "SQL Joins": [
   ("Which join returns all left-table rows plus matching right-table rows?", "INNER JOIN", "LEFT OUTER JOIN", "CROSS JOIN", "SELF JOIN", "B", "LEFT OUTER JOIN keeps unmatched left rows with NULLs on the right."),
   ("A CROSS JOIN of tables with 4 and 5 rows returns how many rows?", "9", "20", "5", "4", "B", "Cartesian product: 4 x 5 = 20.")]},
 "Operating Systems": {
  "Process Scheduling": [
   ("Which algorithm can starve long processes?", "FCFS", "Round Robin", "Shortest Job First", "None of these", "C", "SJF keeps favouring short jobs, so long ones may wait indefinitely."),
   ("Round Robin with a very large time quantum behaves like", "FCFS", "SJF", "Priority scheduling", "MLFQ", "A", "Every process finishes within one quantum, i.e. first come first served.")],
  "Deadlocks": [
   ("Which is NOT a necessary condition for deadlock?", "Mutual exclusion", "Hold and wait", "Preemption", "Circular wait", "C", "The condition is NO preemption; allowing preemption breaks deadlock."),
   ("Banker's algorithm is used for", "Deadlock avoidance", "Process scheduling", "Paging", "Disk scheduling", "A", "It checks whether granting a request leaves the system in a safe state.")],
  "Memory Management": [
   ("Which page replacement algorithm can suffer from Belady's anomaly?", "LRU", "Optimal", "FIFO", "Stack-based algorithms", "C", "FIFO can fault more with more frames; stack algorithms cannot."),
   ("Thrashing occurs when", "A process spends more time paging than executing", "The disk is full", "There are too few processes", "The cache is very large", "A", "Excessive page faults leave the CPU mostly waiting on I/O.")]},
 "Computer Networks": {
  "OSI and TCP/IP": [
   ("Which OSI layer is responsible for routing?", "Data Link", "Network", "Transport", "Session", "B", "The Network layer forwards packets between networks using logical addresses."),
   ("TCP operates at which layer?", "Network", "Transport", "Application", "Physical", "B", "TCP and UDP are Transport layer protocols.")],
  "IP Addressing": [
   ("Usable host addresses in a /24 network?", "256", "255", "254", "253", "C", "2^8 = 256 minus network and broadcast addresses = 254."),
   ("Which class has the default mask 255.255.0.0?", "Class A", "Class B", "Class C", "Class D", "B", "Class B defaults to /16.")],
  "Transport Layer": [
   ("A TCP connection is established using a", "Two-way handshake", "Three-way handshake", "Four-way handshake", "No handshake", "B", "SYN, SYN-ACK, ACK."),
   ("Which protocol is connectionless?", "TCP", "UDP", "FTP", "SMTP", "B", "UDP sends datagrams without establishing a connection.")]},
}


def seed_questions(db):
    if db.query(Question).count():
        return
    for subj, topics in CATALOG.items():
        for topic, qs in topics.items():
            for t, a, b, c, d, ans, ex in qs:
                db.add(Question(subject_name=subj, topic_name=topic, text=t, option_a=a, option_b=b,
                                option_c=c, option_d=d, answer=ans, explanation=ex, verified=True))
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    db.commit()
