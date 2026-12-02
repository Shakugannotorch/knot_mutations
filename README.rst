Database of Conway mutations of knots up to 16 crossings
=================================================================================

This repository stores the database of Conway mutation classes and their certificates for all prime knots up to 16 crossings, accompanying the paper

  Stavros Garoufalidis, Shana Yunsheng Li, Daniel Tubbenhauer, and Victor L. Zhang, *Table of mutant knots with at most 16 crossings*, `arXiv <https://arxiv.org/abs/2611.40636>`_.

and includes the source code for the Python module :code:`knot_mutations` 
which packages them up for use.

The code that generated the mutation data can be found at `knot-mutation-certificates <https://github.com/dustbringer/knot-mutation-certificates>`_.

Installation
========

To install this package, do::

  python -m pip install --upgrade git+https://github.com/Shakugannotorch/knot_mutations.git

or, if you are using SageMath::

  sage -pip install --upgrade git+https://github.com/Shakugannotorch/knot_mutations.git

The above command should be able to automatically install :code:`spheorgram` and :code:`snappy_16_knots`, which are prerequisites of this packgae, if they are not readily installed.

Usage
========

The main functions of this module are::

  is_chiral(name)
  lookup(name, build=True)
  by_size(size, with_chiral=True, build=True)
  certs_from(src_name, build=True)
  iter_certs(build=True)

all at the top level of the module. To use this module, import it first::

  >>> import knot_mutations

The following command reads the chirality of a given knot from our database::

  >>> knot_mutations.is_chiral('4a1')
  False
  >>> knot_mutations.is_chiral('11n34')
  True

To lookup mutation classes::

  >>> knot_mutations.lookup('4a1')
  (<Link 4a1: 1 comp; 4 cross>,)
  >>> knot_mutations.lookup('11n34')
  (<Link 11n34: 1 comp; 11 cross>, <Link 11n42: 1 comp; 11 cross>)
  >>> knot_mutations.lookup('12n365')
  (<Link 12n364: 1 comp; 12 cross>, <Link 12n365@Mirror: 1 comp; 12 cross>)

Plain string tuples of knot names are returned with the flag :code:`build=False`::

  >>> knot_mutations.lookup('11n34', build=False)
  ('11n34', '11n42')
  >>> knot_mutations.lookup('12n365', build=False)
  ('12n364', '12n365@Mirror')

where we add a :code:`'@Mirror'` suffix if a chiral knot is mirrored in the class.
The map forgetting the chirality of knots is applied by passing the flag :code:`with_chiral=False`::
  
  >>> knot_mutations.lookup('12n365', with_chiral=False, build=False)
  ('12n364', '12n365')

Forgetting the chirality may change sizes of mutation classes, for example::

  >>> knot_mutations.lookup('14a506', build=False)
  ('14a486', '14a506', '14a506@Mirror', '14a731')
  >>> knot_mutations.lookup('14a506', with_chiral=False, build=False)
  ('14a486', '14a506', '14a731')

The method :code:`by_size` returns an iterator going through all mutation classes with the given size::

  >>> mut_iter = knot_mutations.by_size(2, build=False)
  >>> next(mut_iter)
  ('11a19', '11a25')
  >>> next(mut_iter)
  ('11a19@Mirror', '11a25@Mirror')
  >>> next(mut_iter)
  ('11a24', '11a26')

Again, the map forgetting the chirality of knots is applied by passing the flag :code:`with_chiral=False`::

  >>> mut_iter = knot_mutations.by_size(2, with_chiral=False, build=False)
  >>> next(mut_iter)
  ('11a19', '11a25')
  >>> next(mut_iter)
  ('11a24', '11a26')

This gives an easy way to check the number of mutation classes with a given size::

  >>> len(list(by_size(4, build=False)))
  51452
  >>> len(list(by_size(4, with_chiral=False, build=False)))
  25677

Note that the above two commands would take a while if :code:`build=True` is used due to the cost of building knots in :code:`Spherogram`.

To read mutation certificates in the database::

  >>> knot_mutations.certs_from('11n34')
  [Mutation cert from 11n34 to 11n42 with 5 + 6 crossings]
  >>> cert = _[0]
  >>> cert.knots()
  {'11n34': <Link: 1 comp; 11 cross>, '11n42': <Link: 1 comp; 11 cross>}

where :code:`cert.knots()` recreates the knots from the certificate itself.

The following iterates through the first 10 certificates stored in the database::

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

This module automatically uses :code:`Spherogram` to build knots. In contrast, :code:`SnapPy` needs to be imported explicitly if one wants to build exteriors of knots::

  >>> import knot_mutations, snappy
  >>> cert = knot_mutations.certs_from('11n34')[0]
  >>> K1, K2 = cert.knots().values()
  >>> K1.exterior().identify()
  [11_51(0,0), K11n34(0,0), K11n34(0,0)]
  >>> K2.exterior().identify()
  [11_58(0,0), K11n42(0,0), K11n42(0,0)]

Remarks
========

As of current our data have not included certificates for the following three alternating mutation classes resolved using `Greene's invariant <https://arxiv.org/abs/1103.0487>`_ ::

  ('16a27351', '16a27504')
  ('16a16747', '16a16747@Mirror', '16a19960', '16a20777')
  ('16a258335', '16a258335@Mirror', '16a259485', '16a259789')

Raw Data
========

The raw source for the databases are in::
  
  data/csv

stored as compressed CSV files for the potential convenience of other users. 


How to cite
========

If you used this data in your work, please cite the paper it accompanies as

.. code:: bibtex

  @misc{garoufalidis2026tablemutantknots16,
        title={Table of mutant knots with at most 16 crossings}, 
        author={Stavros Garoufalidis and Shana Yunsheng Li and Daniel Tubbenhauer and Victor L. Zhang},
        year={2026},
        eprint={2611.40636},
        archivePrefix={arXiv},
        primaryClass={math.GT},
        url={https://arxiv.org/abs/2611.40636}, 
  }

If in addition you want to cite this repository explicitly, please cite it as

.. code:: bibtex

  @misc{GaLiTuZh-knot-mutation-data,
    author={Stavros Garoufalidis and Shana Yunsheng Li and Daniel Tubbenhauer and Victor L. Zhang},
    title = {Knot mutation data for the paper {Table of mutant knots with at most 16 crossings}},
    year = {2026},
    publisher = {GitHub},
    journal = {GitHub repository},
    howpublished = {\url{https://github.com/Shakugannotorch/knot_mutations}},
  }