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
    Returns the mutation class the given knot is in.

    >>> lookup('11n34')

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
    Return all known mutation certificates with source being the given knot.

    >>> certs_from('11n34')
    [Mutation cert from 11n34 to 11n42 with 5 + 6 crossings]

    >>> certs_from('12n224')
    [Mutation cert from 12n224@Mirror to 12n62 with 5 + 7 crossings,
     Mutation cert from 12n224@Mirror to 12n66 with 5 + 7 crossings]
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

        certs = [dict(zip(_cert_header, cert)) for cert in ans]

        if not build:
            return certs
        else:
            return [Certificate(cert) for cert in certs]
    except sqlite3.Error as e:
        raise e
    except IndexError as e:
        raise ValueError(
            f"Unknown knot name or no certificate with src being {src_name}"
        )
    finally:
        cursor.close()


def iter_certs(build=True):
    """
    Iterates through all certificates stored in the database.

    TODO: some doc tests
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
