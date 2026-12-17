Documents, Reader & Writer
==========================

Documents
---------

**Module:** ``autosar.xml.document``

.. autoclass:: autosar.xml.document.DocumentMeta
   :members:

.. autoclass:: autosar.xml.document.LoadedDocument
   :members:
   :show-inheritance:

.. autoclass:: autosar.xml.document.Document
   :members:
   :show-inheritance:

ARXML Reader
------------

**Module:** ``autosar.xml.reader``

.. autoclass:: autosar.xml.reader.Reader
   :members: read_file, read_files, read_str, read_str_elem, reset_diagnostics

ARXML Writer
------------

**Module:** ``autosar.xml.writer``

.. autoclass:: autosar.xml.writer.Writer
   :members: write_str, write_file, write_str_elem, write_file_elem
