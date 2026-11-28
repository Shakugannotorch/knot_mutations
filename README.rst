Database of Conway mutations of knots up to 16 crossings
=================================================================================

This repository stores the database of Conway mutation classes, along with certificates for each class, 
of all prime knots up to 16 crossings, and includes the source code for the Python module :code:`knot_mutations` 
which packages them up for use.

To install this package, do::

  python -m pip install --upgrade git+https://github.com/Shakugannotorch/knot_mutations.git

or, if you are using SageMath::

  sage -pip install --upgrade git+https://github.com/Shakugannotorch/knot_mutations.git

The above command should be able to automatically install :code:`spheorgram` and :code:`snappy_16_knots`, which are prerequisites of this packgae, if they are not readily installed.

The main functions of this module are::

  lookup(name, build=True)
  certs_from(src_name, build=True)
  iter_certs(build=True)

all at the top level of the module. To use this module, import it first::

  >>> import knot_mutations

To lookup mutation classes::

  >>> knot_mutations.lookup('11n34')
  (<Link 11n34: 1 comp; 11 cross>, <Link 11n42: 1 comp; 11 cross>)

To read mutation certificates in the database::
  >>> knot_mutations.certs_from('11n34')
  [Mutation cert from 11n34 to 11n42 with 5 + 6 crossings]
  >>> cert = _[0]
  >>> cert.knots()
  {'11n34': <Link: 1 comp; 11 cross>, '11n42': <Link: 1 comp; 11 cross>}

where :code:`cert.knots()` recreates the knots from the certificate itself.

The following iterates through the first 10 certificates stored in the database:

  >>> [cert for _, cert in zip(range(10), knot_mutations.iter_certs())]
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

See the docstrings of the functions for more details.

This module uses Spherogram to build knots automatically. However, SnapPy needs to be imported explicitly if one wants to build exteriors of knots::

  >>> import knot_mutations, snappy
  >>> cert = knot_mutations.certs_from('11n34')[0]
  >>> K1, K2 = cert.knots().values()
  >>> K1.exterior().identify()
  [11_51(0,0), K11n34(0,0), K11n34(0,0)]
  >>> K2.exterior().identify()
  [11_58(0,0), K11n42(0,0), K11n42(0,0)]

The raw source for the databases are in::
  
  data/csv

stored as compressed CSV files for the potential convenience of other users. 

Supplementary material
========

The data in this repository came from the paper "*Table of mutant knots with at most 16 crossings*", `arXiv <todo>`_.

The code that generated the mutation data can be found at `knot-mutation-certificates <https://github.com/dustbringer/knot-mutation-certificates>`_.

