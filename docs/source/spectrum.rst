.. _ref-Spectrum:

The Spectrum Class
==================

Spectrum objects are used link values in an array to a specific physical quantity and associated units.
Conversion between different quantities and units is automated via this class.

The public ``Spectrum.spectrum_type`` and ``Spectrum.unit`` attributes are enum
values. String inputs remain supported at API boundaries and are normalized to
``SpectrumType`` and ``SpectrumUnit`` values during construction or conversion.

spectrum_type
-------------
- wavelength
- frequency
- energy
- angularfrequency
- wavenumber

unit
----
- meter [wavelength]
- centimeter [wavelength]
- micrometer [wavelength]
- nanometer [wavelength]
- angstrom [wavelength]
- hertz [frequency]
- electronvolt [energy]
- 1/s [angular frequency]
- 1/cm [wavenumber]

Aliases
-------
Common aliases such as ``m``/``meter``/``metre``,
``cm``/``centimeter``/``centimetre``, ``um``/``micrometer``/``micrometre``,
``nm``/``nanometer``/``nanometre``, ``a``/``angstrom``, ``hz``/``hertz``,
and ``ev``/``electronvolt`` are accepted.

Display Labels
--------------
Display helpers prefer typographic labels by default, for example ``μm`` and
``Å``. Pass ``ascii_only=True`` to return pure-ASCII labels such as ``um`` and
``angstrom``.

Precision
---------
Unit and spectrum-type conversions preserve floating point results without
rounding internally. Use tolerance-based comparisons for converted values.
Inverse conversions preserve the existing zero and infinity behavior: ``0`` is
converted to ``inf`` and ``inf`` is converted to ``0``.

Full API
--------

.. automodule:: spectrum
                :members:
