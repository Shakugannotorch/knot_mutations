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


def _sort_key_tup(tup):
    name = tup[0].split("@")[0]

    for s in ("a", "n"):
        if s in name:
            c, i = name.split(s)
            return [int(c), s, int(i)]


def _query_by_value(cursor, query, value):
    try:
        cursor.execute(query, (value,))
        return cursor.fetchall()
    except sqlite3.Error as e:
        raise e
    except IndexError as e:
        raise ValueError(f"Unknown knot name: {value}")
    finally:
        cursor.close()


def is_chiral(name):
    """
    Return the chirality of the given knot in the HTW table.

    >>> is_chiral('4a1')
    False
    >>> is_chiral('11n34')
    True
    """
    if name[0] == "K":
        name = name[1:]

    cursor = _classes_conn.cursor()

    query = f"SELECT chiral FROM mutation_classes WHERE name = ?"

    # `chiral` is stored as an INTEGER (0/1), so sqlite3 already returns an int.
    ans = bool(_query_by_value(cursor=cursor, query=query, value=name)[0][0])

    return ans


def _contain_achiral(tup):
    for name in tup:
        name = name.split("@")[0]
        if not is_chiral(name):
            return True

    return False


def _apply_mirror(tup):
    mtup = []

    for name in tup:
        is_mirror = "@" in name
        um_name = name.split("@")[0]
        if is_mirror:
            mtup.append(um_name)
        else:
            mtup.append(um_name + "@Mirror")

    return tuple(mtup)


def lookup(name, with_chiral=True, build=True):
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

    Return the tuple without chirality information if with_chiral=False.

    >>> lookup('12n365', with_chiral=False, build=False)
    ('12n364', '12n365')

    Forgetting the chirality may change sizes of mutation classes.

    >>> lookup('14a506', build=False)
    ('14a486', '14a506', '14a506@Mirror', '14a731')
    >>> lookup('14a506', with_chiral=False, build=False)
    ('14a486', '14a506', '14a731')
    """

    if name[0] == "K":
        name = name[1:]

    cursor = _classes_conn.cursor()

    query = f"""
        SELECT
            mutation_class_HTW{'_plus' if with_chiral else ''}
        FROM
            mutation_classes
        WHERE
            name = ?
    """

    ans = ast.literal_eval(
        _query_by_value(cursor=cursor, query=query, value=name)[0][0]
    )

    if not build:
        return ans
    else:
        return tuple(build_knot_with_chiral(K) for K in ans)


def by_size(size, with_chiral=True, build=True):
    """
    Iterates through all mutation classes with the given size.

    >>> len(list(by_size(9)))
    6

    Yield plain string tuples if build=False. This is recommended
    to obtain the counts for sizes, since building would be slow if
    the number of classes is large.

    >>> mut_iter = by_size(2, build=False)
    >>> next(mut_iter)
    ('11a19', '11a25')
    >>> next(mut_iter)
    ('11a19@Mirror', '11a25@Mirror')
    >>> next(mut_iter)
    ('11a24', '11a26')

    >>> len(list(by_size(4, build=False)))
    51452

    Return the tuples without chirality information if with_chiral=False.

    >>> mut_iter = by_size(2, with_chiral=False, build=False)
    >>> next(mut_iter)
    ('11a19', '11a25')
    >>> next(mut_iter)
    ('11a24', '11a26')

    >>> len(list(by_size(4, with_chiral=False, build=False)))
    25677
    """
    size = int(size)

    cursor = _classes_conn.cursor()

    query = f"""
        SELECT
            mutation_class_HTW{'_plus' if with_chiral else ''}
        FROM
            mutation_classes
        WHERE
            mutation_size_HTW{'_plus' if with_chiral else ''} = ?
    """

    res = _query_by_value(cursor=cursor, query=query, value=size)
    res = set(res)
    res = [ast.literal_eval(tup[0]) for tup in res]

    if with_chiral:
        ans = []
        for tup in sorted(res, key=_sort_key_tup):
            ans.append(tup)
            if not _contain_achiral(tup):
                ans.append(_apply_mirror(tup))
    else:
        ans = sorted(res, key=_sort_key_tup)

    for tup in ans:
        if not build:
            yield tup
        else:
            yield tuple(build_knot_with_chiral(K) for K in tup)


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
