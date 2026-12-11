> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 27 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 27: Database Systems

### 27.1 From File Systems to Databases

The file system has already solved the problem of "storing byte streams persistently on a block device": it maintains a carefully designed data structure on the device and supports recovery after a crash. But from an application's point of view, the file system offers only a set of "raw" APIs — files (byte arrays) and directories. We always access files through applications: slide decks, homework documents, and movies are essentially data structures defined by the applications themselves, which also explains why the crash consistency of applications matters. Hence a natural question: is there a better way to store application data than "files"?

Software is the projection of physical-world processes into the information world, and it is born with the need to persist data: student records, orders, payment logs, maintenance records... Peel away the shells of these applications, and what remains is CRUD — create, read, update, delete — over persistent data structures. This lecture follows the question "how to do persistence well", from naive file-based solutions all the way to modern database systems.

### 27.2 Two Naive Solutions: Directory Trees and Persistent Data Structures

The easiest approach is to keep using files and organize application data as a directory tree. Take a course-enrollment system as an example: "Everything is a File" means the directory structure below is by itself already a usable database:

```text
ehall.nju.edu.cn/teacherJxrwApp/22020230/4
├── enrollment
│   ├── 231220001.md
│   └── ...
├── syllabus
│   ├── 1-intro.md
│   └── ...
└── textbook
    └── 1-ostep.md
```

- UNIX tools (find, grep, ...) work directly on it, and symlinks can even implement "references" (for example, enroll/id pointing to a student's file);
- data is plain text, automatically friendly to automation tools and AI agents — a very big advantage;
- the price is that crash consistency must be implemented with care (append-only is the safe choice), every operation detours through the file-system API with hidden read/write amplification, and performance suffers.

A more radical approach bypasses the file-system abstraction and places the data structure directly on a file (a virtual disk), the way ELF, BMP, and other file formats define their structures on disk:

```c
struct superblock {
    struct student *s;
    struct course  *c;
};
struct student { char stuid[16]; /* ... */ };
struct course  { char cid[16];   /* ... */ };
```

Managing the data then becomes implementing CRUD on these structures (expel(s), enroll(s, c), ...). You can even mmap the whole data structure into memory and persist pointers directly, as long as the structures are always mapped at fixed positions and a dedicated allocator always allocates from fixed locations. Beware: an mmap region is not written back automatically — you need msync(2), and msync alone does not guarantee crash consistency either; an extra fdatasync is still required.

One step further along this road: reserve a small "log area" in the superblock; every operation first writes all of its side effects into the log and flushes it, and only then executes the operation and clears the log — you have just implemented a write-ahead log. Congratulations: you have invented a "single-level store" operating system, an idea that may well be revived in the age of persistent memory.

### 27.3 Relational Databases: Everything Is a Table

The demands on "truly usable persistence" come in three groups: usability (handle almost any kind of data structure, easy for anyone to pick up); performance (the whole school registers for courses at once, so the system must not fall over — no "one giant lock saves the day"); persistence and consistency (no data loss on failure, and support for multi-write — for example, batch-importing enrollments as all-or-nothing). Does something that satisfies all of these at once really exist?

First reflect on how we implement data structures at all: our computers are pointer machines — you do not even need "arrays"; malloc a fixed-size block and link objects with pointers, and any data structure follows. Discrete mathematics tells us that the whole computing world is formalized over binary relations:

```c
struct node {
    char value[32];               // Record
    struct node *left, *right;    // Pointers
};
```

The relational model gives a surprisingly simple answer: everything is a table. Each row is an object, and objects reference each other by id (keys); a struct is one row of a table; queries over "objects and pointers" pair the keys with JOINs:

```text
SELECT Courses.Title
FROM Student
JOIN Takes_Course
    ON Student.ID = Takes_Course.ID         -- Key
JOIN Courses
    ON Takes_Course.ClassID = Courses.ClassID  -- Key
WHERE Student.Name LIKE '张%'
```

This is the relational model proposed by Edgar F. Codd in "A relational model of data for large shared data banks", which earned him the 1981 Turing Award. One sentence from the paper works as the design philosophy of databases: "Future users of large data banks must be protected from having to know how the data is organized in the machine." Systems aimed at end users keep circling back to this paper, whatever their designers originally set out to build.

### 27.4 ACID: Easy to Grasp After This Course

The database's answer to the demands above condenses into four letters — ACID:

| Letter | Name | In one sentence |
| --- | --- | --- |
| A | Atomicity | all writes in a transaction happen together or not at all |
| C | Consistency | a transaction moves the database from one consistent state to another |
| I | Isolation | concurrent execution is equivalent to some serial order (serializability) |
| D | Durability | once committed, data survives crashes |

Better still, transactions can be arbitrarily long and mix in arbitrary computation — a property that matters enormously:

```c
tx_begin();
if (user1.balance < m) tx_abort();  // SQL
user1.balance -= m;                 // SQL
user2.balance += m;                 // SQL
tx_commit();
```

Having taken this course, you find ACID not mysterious at all: push concurrency control to the extreme and you get serial execution behind one giant lock, yet databases perform far better than coarse-grained locking; crash recovery is fully automatic; handing application data to a database is a one-time cure — even when the application itself has bugs, transactions can often rescue the data.

Underneath sit masses of implementation tricks: query optimization (semantics-preserving rewriting), indexes (B+ trees and other data structures), caching, sharding, concurrency control, read/write splitting... As long as the application is not "nation-scale", a database can handle it.

### 27.5 Implementing a Database: An Insanely Complex Concurrent Program

From model to implementation, a database system is exactly the culmination of everything this course said about persistence. Implementing queries amounts to implementing compiler optimizations — rewriting the user's SQL into a semantics-preserving but faster form. Every SQL statement operates on a slice of "a data structure on disk" — Write(x), Read(y) — and, just like a file system, crash consistency is guaranteed by write-ahead logging.

Concurrency control is harder still. Consider these two transactions:

```text
T_1: tx_begin(); x = 1; may_crash(); y = 2; tx_commit()
T_2: tx_begin(); y = 1; sleep(100000); x = 2; tx_commit()
```

Since a transaction may run arbitrary code, the database can only lock as it goes: two-phase locking (2PL) acquires locks before touching objects, pairs with deadlock detection, rolls back on deadlock, and releases locks at commit; MVCC instead writes every modification as a new version (copy-on-write) and merges at commit, rolling back on conflict — like opening a new git branch for each transaction and merging into main at commit.

The on-disk data structures are equally familiar. A B+ tree keeps sorted keys in page-sized nodes and supports both point lookups and range scans with a very low tree height — the textbook index structure; an LSM-Tree turns random writes into sequential ones, batching in memory and merging level by level (see 27.6). SQLite, found everywhere, is the perfect specimen: a file-based, SQL-speaking "data structure", embedded throughout Android, iOS, macOS, and Chrome, zero-configuration (distributions ship libsqlite3.so) — an ideal first database for young programmers.

### 27.6 From SQL to NoSQL, NewSQL, and Vector Databases

"Transparent" SQL strains under nation-scale applications. A chat app querying the latest ten messages writes a query like the following — correct, but all the pressure lands on the database engine:

```text
SELECT *
FROM chat_records
WHERE (sender_id = @user_id1 AND receiver_id = @user_id2)
   OR (sender_id = @user_id2 AND receiver_id = @user_id1)
ORDER BY timestamp DESC
LIMIT 10
```

Sharding, table splitting, read/write splitting, indexes, caching, query optimization... The database can never predict what queries programmers will write; offering a feature invites its abuse, and performance bugs follow. This is the technical debt that no "systems" software escapes — fork() set the precedent.

The fix is subtraction: support only a subset that is "good enough" yet scales out — a key-value store. The application manages everything by keys (names like user:{uid} and user:{uid}:like_history); values may be lists supporting append/pop/range; hashing the keys spreads the load across machines. The key optimization is "everything is append-only": sequential writes are far friendlier to storage devices (especially SSDs) than random ones, and the idea happens to match the real workload of key-value stores — recently written data is used most often.

This route has many landmarks. Redis keeps the whole key-value store in memory (with String, List, Set, Hash, Sorted Set, Stream structures, and even MULTI/WATCH/EXEC transactions) and is the archetypal high-performance cache; NoSQL databases offer a subset of SQL — MongoDB (documents; values are Binary JSON) and Cassandra (columns; CQL is still tables, to constrain abuse); NewSQL simply offers full SQL: Google Spanner, TiDB, CockroachDB.

Finally, AI applications bring a new piece of infrastructure: vector databases. An embedding model maps context into high-dimensional vectors — the closer the distance, the closer the semantics; vector databases store and index these vectors and use approximate nearest-neighbor (ANN) search to return the "closest" documents. You can see the same lineage as this course: a data structure on disk, only the query is now a vector distance.

### 27.7 Takeaways

- A database system is the culmination of the OS persistence problem: concurrency control (mutual exclusion and synchronization), crash consistency (WAL), on-disk data structures (B+ trees, LSM-trees), and API design — every piece of this course shows up;
- in ACID, atomicity and durability come from WAL and fsync, and isolation from 2PL or MVCC — the very mechanisms of this course, reincarnated inside a database;
- the heart of the relational model is "everything is a table" plus "pairing by keys", freeing data organization from pointers;
- when generality becomes a burden, subtract (key-value, append-only, LSM) — a recurring move in systems design;
- MiniLab M9 (libkvdb) has you hand-write the minimal shape of a WAL.

### 27.8 Reading

- OSTEP, the "Crash Consistency: FSCK and Journaling" chapter (same ancestry as WAL);
- CMU 15-445 Database Systems (Andy Pavlo) — one of the best open courses on database implementation;
- the official SQLite documentation: a real, readable database implementation;
- MiniLab M9 on this site, "[M9] Key-Value Database libkvdb": turn this lecture's WAL into code.
