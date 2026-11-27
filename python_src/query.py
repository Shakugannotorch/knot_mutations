from __future__ import print_function
import sys, sqlite3, re, os, random, spherogram, ast
from .certificate import Certificate

# This module uses sqlite3 databases with multiple tables.
# The path to the database file is specified at the module level.
from .sqlite_files import __path__ as sqlite_paths

sqlite_path = sqlite_paths[0]
classes_db_path = os.path.join(sqlite_path, "mutation_classes_3-16c.sqlite")
certs_db_path = os.path.join(sqlite_path, "mutation_certificates_3-16c.sqlite")


def connect_to_db(db_path):
    """
    Open the given sqlite database, ideally in read-only mode.
    """
    if sys.version_info >= (3, 4):
        uri = "file:" + db_path + "?mode=ro"
        return sqlite3.connect(uri, uri=True)
    elif sys.platform.startswith("win"):
        try:
            import apsw

            return apsw.Connection(db_path, flags=apsw.SQLITE_OPEN_READONLY)
        except ImportError:
            return sqlite3.connect(db_path)
    else:
        return sqlite3.connect(db_path)


_classes_conn = connect_to_db(classes_db_path)
_certs_conn = connect_to_db(certs_db_path)

_cert_header = ["src", "dst", "tangle", "tangle_bdry", "tangle_cmpl", "mut_type"]


def build_knot_with_chiral(name):
    is_mirror = "@" in name

    name = name.split("@")[0]

    K = spherogram.Link(name)

    if is_mirror:
        K = K.mirror()
        K.name = name + "@Mirror"

    return K


def lookup(name, build=True):
    """
    Returns the mutation class the given knot is in as a tuple of knots.

    >>> lookup('4a1')
    (<Link 4a1: 1 comp; 4 cross>,)
    >>> lookup('11n34')
    (<Link 11n34: 1 comp; 11 cross>, <Link 11n42: 1 comp; 11 cross>)
    >>> lookup('12n365')
    (<Link 12n364: 1 comp; 12 cross>, <Link 12n365@Mirror: 1 comp; 12 cross>)

    Return plain string tuples if build=False.

    >>> lookup('4a1', build=False)
    ('4a1',)
    >>> lookup('11n34', build=False)
    ('11n34', '11n42')
    >>> lookup('12n365', build=False)
    ('12n364', '12n365@Mirror')
    """

    if name[0] == "K":
        name = name[1:]

    cursor = _classes_conn.cursor()

    query = f"""
        SELECT
            mutation_class
        FROM
            mutation_classes
        WHERE
            name = ?
    """

    try:
        cursor.execute(query, (name,))

        ans = ast.literal_eval(cursor.fetchall()[0][0])

        if not build:
            return ans
        else:
            return tuple(build_knot_with_chiral(K) for K in ans)
    except sqlite3.Error as e:
        raise e
    except IndexError as e:
        raise ValueError(f"Unknown knot name: {name}")
    finally:
        cursor.close()


def certs_from(src_name, build=True):
    """
    Return all known mutation certificates with source being the given knot
    as a list of certificates.

    >>> certs_from('11n34')
    [Mutation cert from 11n34 to 11n42 with 5 + 6 crossings]
    >>> certs_from('12n224')
    [Mutation cert from 12n224@Mirror to 12n62 with 5 + 7 crossings,
     Mutation cert from 12n224@Mirror to 12n66 with 5 + 7 crossings]

    Return plain dictionaries with strings if build=False.

    >>> certs_from('11n34', build=False)
    [{'src': '11n34',
        'dst': '11n42',
        'tangle': '[[3,1,4,0],[1,7,2,6],[7,3,8,2],[11,4,12,5],[5,12,6,13]]',
        'tangle_bdry': '[8,13,11,0]',
        'tangle_cmpl': '[[8,16,9,15],[20,9,21,10],[10,17,11,18],[18,13,19,14],[14,19,15,20],[16,0,17,21]]',
        'mut_type': '0'}]
    >>> certs_from('12n224', build=False)
    [{'src': '12n224@Mirror',
        'dst': '12n62',
        'tangle': '[[0,3,1,4],[6,1,7,2],[2,7,3,8],[13,5,14,4],[5,13,6,12]]',
        'tangle_bdry': '[0,8,12,14]',
        'tangle_cmpl': '[[21,8,22,9],[9,20,10,21],[15,11,16,10],[11,17,12,16],[17,15,18,14],[23,19,0,18],[19,23,20,22]]',
        'mut_type': '0'},
       {'src': '12n224@Mirror',
        'dst': '12n66',
        'tangle': '[[13,5,14,4],[5,13,6,12],[15,11,16,10],[11,17,12,16],[17,15,18,14]]',
        'tangle_bdry': '[6,10,18,4]',
        'tangle_cmpl': '[[0,3,1,4],[6,1,7,2],[2,7,3,8],[21,8,22,9],[9,20,10,21],[23,19,0,18],[19,23,20,22]]',
        'mut_type': '0'}]
    """

    if src_name[0] == "K":
        src_name = src_name[1:]

    cursor = _certs_conn.cursor()

    query = f"""
        SELECT
            {', '.join(_cert_header)}
        FROM
            mutation_certificates
        WHERE
            src = ?
    """

    try:
        cursor.execute(query, (src_name,))
        ans = cursor.fetchall()
        cursor.execute(query, (f"{src_name}@Mirror",))
        ans += cursor.fetchall()
    except sqlite3.Error as e:
        raise e
    finally:
        cursor.close()

    if not ans:
        # Find out if the knot name is valid (i.e. in the HT table)
        _ = lookup(src_name, build=False)

    certs = [dict(zip(_cert_header, cert)) for cert in ans]

    if not build:
        return certs
    else:
        return [Certificate(cert) for cert in certs]


def iter_certs(build=True):
    """
    Iterates through all certificates stored in the database.

    >>> [cert for _, cert in zip(range(10), iter_certs())]
    [Mutation cert from 11a19 to 11a25 with 5 + 6 crossings,
        Mutation cert from 11a24 to 11a26 with 5 + 6 crossings,
        Mutation cert from 11a44 to 11a47 with 5 + 6 crossings,
        Mutation cert from 11a47 to 11a44 with 5 + 6 crossings,
        Mutation cert from 11a57 to 11a231 with 6 + 5 crossings,
        Mutation cert from 11a231 to 11a57 with 6 + 5 crossings,
        Mutation cert from 11a251 to 11a253 with 5 + 6 crossings,
        Mutation cert from 11a252 to 11a254 with 5 + 6 crossings,
        Mutation cert from 11n34 to 11n42 with 5 + 6 crossings,
        Mutation cert from 11n42 to 11n34 with 5 + 6 crossings]
    """

    cursor = _certs_conn.execute(
        f"SELECT {', '.join(_cert_header)} FROM mutation_certificates"
    )
    for row in cursor:
        cert = dict(zip(_cert_header, row))

        if not build:
            yield cert
        else:
            yield Certificate(cert)

    cursor.close()
