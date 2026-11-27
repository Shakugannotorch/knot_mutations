The database of Conway mutations of knots up to 16 crossings
=================================================================================

This repository stores the database of Conway mutation classes, along with certificates for each class, 
of all prime knots up to 16 crossings, and includes the source code for the Python module :code:`knot_mutations` 
which packages them up for use.

To install this package, do::

  python -m pip install --upgrade git+https://github.com/Shakugannotorch/knot_mutations.git

or, if you are using SageMath::

  sage -pip install --upgrade git+https://github.com/Shakugannotorch/knot_mutations.git

The above command should be able to automatically install :code:`spheorgram` and :code:`snappy_16_knots`, which are prerequisites of this packgae, if they are not readily installed.

The raw source for the tables are in::
  
  data/csv

stored as plain text CSV files for the potential convenience of other users. 
