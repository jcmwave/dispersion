.. _ref-Models:

Analytical Models
=================

Analytical model classes define spectral data from model parameters, such as
Sellmeier, Cauchy, Drude, and related refractive-index or permittivity models.
These classes live in ``dispersion.models`` and are also exported from the
package root for convenience.

``Model`` is an abstract ``SpectralData`` subclass. Each concrete model declares
its required spectrum type, unit, and output as class metadata. This metadata is
validated in one place when the model is created.

Model Registry
--------------

Serialized model names are resolved through the explicit
``dispersion.models.MODEL_REGISTRY`` mapping. Use
``dispersion.models.get_model_class(name)`` to look up a model class by its
serialized name. Unknown names raise ``NameError`` with the registered model
names listed in the message.

Full API
--------

.. automodule:: dispersion.models
                :members:
