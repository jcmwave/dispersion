"""provides functions for reading and writing files.

implements a set of functions for reading and writing yaml files. Also
implements a reader and writer object for interfacing with material data files.

Functions
---------
validate_table
    checks that tabulated data can be interpolated
fix_table
    removes rows of table which stop interpolation from happening
_str_table_to_numeric
    convert a string table to a numpy array
read_yaml_file
    convert a file with yaml format to dict
read_yaml_string
    convert a string with yaml format to dict
write_yaml_file
    write dict to a yaml format file
print_yaml_string
    print a dict in yaml format to stdout
prepend_text_to_file
    add text to start of a file
valid_file_name
    check if file name is valid for this operating system

Classes
-------
Reader
    reads refractive index data from file
Writer
    writes refractive index data to file
"""
import os
import sys
import re
import tempfile
import shutil
from typing import Any
import numpy as np
from ruamel.yaml import YAML
from ruamel.yaml import scalarstring
from ruamel.yaml.comments import CommentedMap
#from dispersion.material import _str_table_to_numeric

def multi_key(dict_obj: dict[Any, Any], key_set: set[Any]) -> Any:
    for key in key_set:
        if key in dict_obj:
            return dict_obj[key]
    else:
        raise KeyError("None of the keys {}".format(key_set) +
                       " were present")

def _numeric_to_string_table(table: Any) -> str:
    """
    returns a string representation of a numpy array
    """
    string_array = np.array2string(table)
    no_brackets = re.sub(r'[\[\]]', '', string_array)
    no_indent = re.sub(r'\n ', r"\n", no_brackets)
    no_indent = no_indent.rstrip().lstrip()
    return no_indent

def _str_table_to_numeric(table: Any) -> np.ndarray[Any, Any]:
    '''
    takes tabulated data in string form
    and converts to a numpy array
    '''
    numeric_table: Any
    if isinstance(table, np.ndarray):
        numeric_table = table
    elif isinstance(table, str):
        #table is a str
        numeric_table = []
        for row in table.split('\n'):
            if row.isspace() or row == "":
                break
            numeric_col = []
            for col in row.split():
                numeric_col.append(float(col))
            numeric_table.append(numeric_col)
        numeric_table = np.array(numeric_table)

    else:
        raise TypeError("table of type " +
                        "{} cannot be parsed".format(type(table)))
    if validate_table(numeric_table) is False:
        numeric_table = fix_table(numeric_table)
    return numeric_table



def validate_table(tabulated_data: np.ndarray[Any, Any]) -> Any:
    '''
    check that spectral part (first column) is
    monotonically increasing to be able to interpolate
    '''
    return np.all(tabulated_data[1:, 0] > tabulated_data[:-1, 0])


def fix_table(tabulated_data: np.ndarray[Any, Any]) -> np.ndarray[Any, Any]:
    '''
    throw out rows which break strict monotonicity
    '''
    n_cols = tabulated_data.shape[1]
    new_rows = [tabulated_data[0, :]]
    last_valid = tabulated_data[0, 0]
    for row in range(1, tabulated_data.shape[0]):
        if not tabulated_data[row, 0] > last_valid:
            continue
        else:
            new_rows.append(tabulated_data[row, :])
            last_valid = tabulated_data[row, 0]
    return np.array(new_rows).reshape(-1, n_cols)

def read_yaml_file(file_path: str) -> Any:
    """opens yaml file and returns contents as a dict like.

    Parameters
    ----------
    file_path: str
        path to the yaml file

    Returns
    -------
    dict-like
        the data from the yaml file
    """
    with open(file_path, 'r', encoding="utf-8") as fpt:
        yaml_obj = YAML()
        yaml_data = yaml_obj.load(fpt)
    return yaml_data

def read_yaml_string(string_data: str) -> Any:
    """converts a string in yaml format to a dict like.

    Parameters
    ----------
    string_data: str
        string in the yaml format

    Returns
    -------
    dict-like
        the data from the yaml file

    Warnings
    --------
    No attempt is made to check if string_data is in correct yaml format.

    """
    yaml_obj = YAML()
    yaml_data = yaml_obj.load(string_data)
    return yaml_data

def write_yaml_file(file_path: str, dict_like: Any) -> None:
    """write a dict_like object to a file using the given file path.

    Parameters
    ----------
    file_path: str
        path with file name and extension
    dict_like: dict-like
        the data to be written to file
    """
    with open(file_path, 'w', encoding='utf8') as fpt:
        yaml_obj = YAML()
        yaml_obj.indent(mapping=4, sequence=4, offset=2)
        scalarstring.walk_tree(dict_like)
        yaml_obj.dump(dict_like, fpt)

def print_yaml_string(dict_like: Any) -> None:
    """print a dict_like object to stdout in yaml format.

    Parameters
    ----------
    dict_like: dict-like
        the data to be written to printed
    """
    yaml_obj = YAML()
    yaml_obj.dump(dict_like, sys.stdout)

def prepend_text_to_file(file_path: str, text: str, extra_line: bool = False) -> None:
    """
    read information from a file and rewrite with text prepended
    """
    with open(file_path, 'r', encoding='utf8') as fpt:
        current_text = fpt.read()

    with open(file_path, 'w', encoding='utf8') as fpt:
        text = text.rstrip('\n\r')
        text = text.replace("\n", "\n#")
        text = "#" + text
        text += "\n"
        if extra_line:
            text += "\n"
        fpt.write(text)
        fpt.write(current_text)

def valid_file_name(filename: str) -> bool:
    """
    test if filename is valid

    create a file with the filename in a temporary directory and delete the
    directory afterwards.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, filename)
        try:
            open(file_path, 'r')
            return True
        except IOError:
            try:
                open(file_path, 'w')
                return True
            except IOError:
                return False


class Reader():
    """interface for reading refractive index data from file.

    Attributes
    ----------
    file_path: str
        path to the file to be read
    extension: str
        file type to read
    default_file_dict: dict
        default values to use

    Methods
    -------
    read_file
        read the associated file
    """

    FILE_META_DATA_KEYS = {"Comment", "Reference", "Author",
                           "Name", "FullName", "MetaComment"}

    DATASET_META_DATA_KEYS = {'ValidRange', 'DataType',
                              'SpectrumType', 'Unit',
                              'Yields'}

    TEXT_FILE_META_DATA_KEYS = ['Reference', 'Author',
                                'FullName', 'Name', 'Comment']

    TEXT_DATASET_META_DATA_KEYS = ['SpectrumType', 'Unit', 'DataType']

    TEXT_KEY_ALIASES = {"Reference": "REFERENCES",
                        "Author": "AUTHOR",
                        "FullName": "FULLNAME",
                        "Name": "NAME",
                        "Comment": "COMMENTS"}

    def __init__(self, file_path: str,
                 default_spectrum_type: str = 'wavelength',
                 default_unit: str = 'nanometer',
                 default_data_type: str | None = None) -> None:
        self.file_path = file_path
        fname, extension = os.path.splitext(file_path)
        self.extension = extension
        self.default_spectrum_type = default_spectrum_type
        self.default_unit = default_unit
        self.default_data_type = default_data_type
        self.generated_header_text = ""
        self.default_file_dict = self._create_default_file_dict()

    def _create_default_file_dict(self) -> dict[str, Any]:
        """default values for the material data."""
        file_dict: dict[str, Any] = {'MetaData': {}}
        for mdk in Reader.FILE_META_DATA_KEYS:
            file_dict['MetaData'][mdk] = ""
        file_dict['Datasets'] = [Reader._create_default_data_dict()]
        file_dict['MetaData']['Specification'] = {}
        #file_dict['MetaComment'] = ""
        file_dict['FilePath'] = self.file_path
        return file_dict

    @staticmethod
    def _create_default_data_dict() -> dict[str, Any]:
        """default values for a data set."""
        dataset_dict: dict[str, Any] = {}
        for mdk in Reader.DATASET_META_DATA_KEYS:
            dataset_dict[mdk] = ""
        dataset_dict['Data'] = []
        return dataset_dict

    def read_file(self) -> dict[str, Any]:
        """reads the material data file from file.

        Returns
        -------
        dict
            the data from the material file
        """
        txt_types = {'.txt', '.csv', '.nk'}
        if self.extension in txt_types:
            return self._read_text_file()
        elif self.extension == '.yml':
            return self._read_yaml_mat_file()
        else:
            raise ValueError("extension " +
                             "{} not supported".format(self.extension) +
                             ", supported extensions are (.yml|.csv|.txt)")

    def _read_text_data(self) -> dict[str, Any]:
        """read data stored in a .txt, .csv or .nk file."""
        fname, ext = os.path.splitext(self.file_path)
        try:
            if ext == '.txt':
                try:
                    data = np.loadtxt(self.file_path, encoding='utf-8')
                except TypeError:
                    with open(self.file_path, encoding = 'utf-8') as fpt:
                        data = np.loadtxt(fpt)
            elif ext == '.csv':
                try:
                    data = np.loadtxt(self.file_path, encoding='utf-8',
                                      delimiter=',')
                except TypeError:
                    with open(self.file_path, encoding = 'utf-8') as fpt:
                        data = np.loadtxt(fpt,delimiter=',')
            elif ext == '.nk':
                try:
                    data = np.loadtxt(self.file_path, encoding='utf-8',
                                      comments=';')
                except TypeError:
                    with open(self.file_path, encoding = 'utf-8') as fpt:
                        data = np.loadtxt(fpt, comments=';')
        except IOError as exc:
            raise exc
        data_dict = self._create_default_data_dict()
        data = np.atleast_2d(data)
        data_dict['Data'] = data
        return data_dict

    def _read_text_comment(self) -> list[str]:
        '''
        returns text from contiguous lines in file beginning with #.
        '''
        comment = []
        with open(self.file_path, 'r', encoding='utf-8') as fpt:
            for line in fpt:
                if line[0] == "#" or line[0] == ';':
                    comment.append(line[1:].rstrip("\n\r"))
                else:
                    return comment
        return comment

    def _read_text_file(self) -> dict[str, Any]:
        """
        text files (.txt,.csv,.nk) may only contain tabulated nk data
        plus metadata. Metadata should be at the beginning of the
        file, one item per line. The line must start with '#' or ';' to
        denote metadata. Metadata is written in the key:value
        structure.
        """

        dataset = self._read_text_data()
        comment = self._read_text_comment()
        file_dict = dict(self.default_file_dict)
        file_dict['Datasets'][0] = dataset
        multi_line_comment = ""
        for line in comment:
            kwd_arg = line.split(":")
            kwd = kwd_arg[0].upper().lstrip()
            if len(kwd_arg) == 1:
                multi_line_comment += line + "\n"
            else:
                arg = ":".join(kwd_arg[1:]).rstrip("\n\r").lstrip()
                #arg = kwd_arg[1].rstrip("\n\r").lstrip()
                valid_key_val = False
                for key in Reader.FILE_META_DATA_KEYS:
                    if kwd.startswith(key.upper()):
                        if key == 'Specification':
                            file_dict['MetaData'][key] = str(arg)
                        else:
                            file_dict['MetaData'][key] = arg
                        valid_key_val = True
                        break
                if valid_key_val is False:
                    for key in Reader.DATASET_META_DATA_KEYS:
                        if kwd.startswith(key.upper()):
                            file_dict['Datasets'][0][key] = arg
                            valid_key_val = True
                            break
                #if valid_key_val is False:
                #    KeyError("keyword " +
                #             "[{}] in comment header invalid".format(kwd))
                #else:
                if valid_key_val is False:
                    multi_line_comment += line + "\n"

        if multi_line_comment != "":
            file_dict['MetaData']['MetaComment'] = multi_line_comment
        dataset = file_dict['Datasets'][0]

        if dataset['DataType'] == "":
            dataset['DataType'] = self._guess_text_data_type(dataset['Data'])
        if dataset['SpectrumType'] == "":
            dataset['SpectrumType'] = self.default_spectrum_type
        if dataset['Unit'] == "":
            dataset['Unit'] = self.default_unit
        self.generated_header_text = self._format_text_header(file_dict)
        return file_dict

    def _guess_text_data_type(self, data: np.ndarray[Any, Any]) -> str:
        """Infer the tabulated data type from the number of columns."""
        if self.default_data_type is not None:
            return self.default_data_type
        if data.shape[1] == 3:
            return 'tabulated nk'
        if data.shape[1] == 2:
            return 'tabulated n'
        raise ValueError("cannot infer DataType from text file with " +
                         "{} columns".format(data.shape[1]))

    def _format_text_header(self, file_dict: dict[str, Any]) -> str:
        """Return canonical comment-prefixed header text for a text file."""
        header = ""
        meta_data = file_dict['MetaData']
        dataset = file_dict['Datasets'][0]
        for key in Reader.TEXT_FILE_META_DATA_KEYS:
            if key in meta_data and meta_data[key] != "":
                alias = Reader.TEXT_KEY_ALIASES[key]
                header += "{}: {}\n".format(alias, meta_data[key])
        for key in Reader.TEXT_DATASET_META_DATA_KEYS:
            if key in dataset and dataset[key] != "":
                header += "{}: {}\n".format(key.upper(), dataset[key])
        return self._comment_header_text(header)

    def _comment_header_text(self, text: str) -> str:
        """Prefix header lines with the comment character for this file type."""
        comment_char = ';' if self.extension == '.nk' else '#'
        header_lines = []
        for line in text.rstrip('\n').split('\n'):
            header_lines.append("{} {}".format(comment_char, line))
        if len(header_lines) == 0:
            return ""
        return "\n".join(header_lines) + "\n"

    def write_header_sidecar(self, sidecar_path: str | None = None) -> str:
        """Write generated header text to a sidecar file and return its path."""
        if self.generated_header_text == "":
            raise ValueError("read_file must be called before writing a header")
        if sidecar_path is None:
            sidecar_path = self.file_path + ".dispersion-header"
        with open(sidecar_path, 'w', encoding='utf8') as fpt:
            fpt.write(self.generated_header_text)
        return sidecar_path

    def prepend_generated_header(self, backup: bool = True,
                                 backup_path: str | None = None) -> str | None:
        """Prepend generated header text to the data file.

        Parameters
        ----------
        backup:
            If True, copy the original file before changing it.
        backup_path:
            Optional backup file path. Defaults to ``<file>.bak``.

        Returns
        -------
        str or None
            The backup path if a backup was created, otherwise None.
        """
        if self.generated_header_text == "":
            raise ValueError("read_file must be called before prepending a header")
        if backup:
            if backup_path is None:
                backup_path = self.file_path + ".bak"
            shutil.copy2(self.file_path, backup_path)
        with open(self.file_path, 'r', encoding='utf8') as fpt:
            current_text = fpt.read()
        with open(self.file_path, 'w', encoding='utf8') as fpt:
            fpt.write(self.generated_header_text)
            fpt.write(current_text)
        if backup:
            return backup_path
        return None

    def _read_yaml_mat_file(self) -> dict[str, Any]:
        '''
        The refractiveindex.info database format
        '''
        #yaml_stream = open(self.file_path, 'r', encoding="utf-8")
        #dir_path = os.path.dirname(os.path.realpath(__file__))
        yaml_data = read_yaml_file(self.file_path)

        file_dict = dict(self.default_file_dict)
        file_dict = self._process_mat_dict(file_dict, yaml_data)
        mcomment = "\n".join(self._read_text_comment())
        mcomment = mcomment[:-1]
        file_dict['MetaData']['MetaComment'] = mcomment
        return file_dict

    def _process_mat_dict(self, file_dict: dict[str, Any], yaml_dict: dict[Any, Any]) -> dict[str, Any]:
        """
        copies raw data from a yaml file to the format used in this package.

        Parameters
        ----------
        file_dict: dict
            dict with the correct field names for creating a materialdata object
        yaml_dict: dict
            dict with the raw data describing a material

        Returns
        -------
        dict
            the updated file_dict
        """
        for kwd in yaml_dict:
            kwd = kwd.upper()
            arg = yaml_dict[kwd]
            valid = False
            if kwd == 'DATA':
                valid = True
                file_dict['Datasets'] = self._process_mat_data_dict(arg)
            elif kwd == 'SPECS':
                valid = True
                file_dict['MetaData']['Specification'] = arg
            if valid is False:
                for key in Reader.FILE_META_DATA_KEYS:
                    if kwd.startswith(key.upper()):
                        file_dict['MetaData'][key] = arg
                        valid = True
                        break
            if valid is False:
                raise KeyError("keyword [{}] in file invalid".format(kwd))
        return file_dict

    def _process_mat_data_dict(self, mat_data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        creates a list of dicts to generate spectral data sets

        Parameters
        ----------
        mat_data: list of dicts
            data for creating spectral data sets

        Returns
        -------
        list of dicts
            formated data for use in this package
        """
        aliases = {'ValidRange': {'validRange', 'range',
                                  'spectra_range', 'wavelength_range'},
                   'DataType': {'DataType', 'type'}}
        dataset_list = []
        for n_data_set, dataset in enumerate(mat_data):
            dataset_list.append(Reader._create_default_data_dict())
            data_dict = dataset_list[-1]
            try:
                data_type = dataset['type'].lstrip()
            except KeyError:
                data_type = dataset['DataType'].lstrip()
            data_dict['DataType'] = data_type
            if (data_type.startswith('formula') or
                    data_type.startswith('model')):
                try:
                    data_dict['Data'] = dataset['coefficients']
                except KeyError:
                    data_dict['Data'] = dataset['Parameters']
            elif data_type.startswith('tabulated'):
                try:
                    data_dict['Data'] = dataset['data']
                except KeyError:
                    data_dict['Data'] = dataset['Data']
            else:
                raise KeyError("data type <{}> invalid".format(data_type))

            for kwd in dataset:
                valid = False
                arg = dataset[kwd]
                kwd = kwd.upper()
                if kwd in {'DATA', 'PARAMETERS', 'COEFFICIENTS'}:
                    valid = True
                for key in Reader.DATASET_META_DATA_KEYS:
                    if valid:
                        break
                    if key in aliases.keys():
                        all_names = aliases[key]
                    else:
                        all_names = {key}
                    for alias in all_names:
                        if kwd == alias.upper():
                            data_dict[key] = arg
                            valid = True
                            break
                if valid is False:
                    raise KeyError("keyword <{}> in file invalid".format(kwd))

        return dataset_list


class Writer():
    """interface for writing refractive index data to file.

    Attributes
    ----------
    file_path: str
        path to the file to be written
    extension: str
        file type to write
    file_name: str
        name of the file
    material: MaterialData
        the material object to be written

    Methods
    -------
    write_file
        write the material data to file

    Notes
    -----
    if data_dict is not an OrderedDict, the order in which the data and
    metadata is written cannot be controlled.
    """

    KEY_ALIASES = {"Reference": "REFERENCES",
                   "Author": "AUTHOR",
                   "FullName": "FULLNAME",
                   "Name": "NAME",
                   "Comment": "COMMENTS",
                   "Specification": "SPECS",
                   "Datasets": "DATA"}

    RII_ALIASES = {"ValidRange": "wavelength_range",
                   "DataType": "type",
                   "Parameters": "coefficients",
                   "Data":"data",
                   "Model:Sellmeier":"formula 1",
                   "Model:Sellmeier2":"formula 2",
                   "Model:Polynomial":"formula 3",
                   "Model:RefractiveIndexInfo":"formula 4",
                   "Model:Cauchy":"formula 5",
                   "Model:Gases":"formula 6",
                   "Model:Herzberger":"formula 7",
                   "Model:Retro":"formula 8",
                   "Model:Exotic":"formula 9"}

    DATA_META_DATA_KEYS = ['Reference', 'Author',
                           'FullName', 'Name', 'Comment']

    DATASET_META_DATA_KEYS = ['ValidRange', 'DataType',
                              'SpectrumType', 'Unit']

    def __init__(self, file_path: str, material: Any) -> None:
        self.file_path = file_path
        fname, extension = os.path.splitext(file_path)
        self.extension = extension
        self.file_name = fname
        self.file_dict = material.prepare_file_dict()
        self.ignore_constant = True
        self.use_rii_aliases = False


    def write_file(self, ignore_constant: bool = True,
                   use_rii_aliases: bool = False) -> None:
        """
        write the data to the file_path
        """
        self.ignore_constant = ignore_constant
        self.use_rii_aliases = use_rii_aliases
        meta_comment = self.file_dict['MetaData'].pop('MetaComment')
        #raise NotImplementedError("writing material files not yet implemented")
        txt_types = {'.txt', '.csv', '.nk'}
        if self.extension in txt_types:
            self._write_text_file()
            if not meta_comment == "":
                prepend_text_to_file(self.file_path, meta_comment)
        elif self.extension == '.yml':
            self._write_yaml_file()
            if not meta_comment == "":
                prepend_text_to_file(self.file_path, meta_comment,
                                     extra_line=True)
        else:
            raise ValueError("extension" +
                             "{} not supported".format(self.extension) +
                             ", supported extensions are (.yml|.csv|.txt)")


    def _write_text_file(self) -> None:
        """
        writer for .txt, .csv and .nk files
        """
        header = ""
        for key in Writer.DATA_META_DATA_KEYS:
            if key in self.file_dict['MetaData']:
                alias = Writer.KEY_ALIASES[key]
                header += "{}: {}\n".format(alias,
                                            self.file_dict['MetaData'][key])


        # for item in Writer.KEY_ALIASES.items():
        #     if item[0] in self.file_dict:
        #         header += "{}: {}\n".format(item[1], self.file_dict[item[0]])
        if len(self.file_dict['Datasets']) < 1:
            raise ValueError("no datasets present in the file dict")
        data_dict = self.file_dict["Datasets"][0]

        spec_type = multi_key(data_dict, {'spectrum_type', 'SpectrumType'})
        header += "SPECTRUMTYPE: {}\n".format(spec_type)
        unit = multi_key(data_dict, {'unit', 'Unit'})
        header += "UNIT: {}\n".format(unit)
        dtype = multi_key(data_dict, {'type', 'DataType'})
        header += "DATATYPE: {}\n".format(dtype)
        # dtype = multi_key(data_dict,{'type','DataType'})
        # if dtype not in {'tabulated_nk', 'tabulated_n'}:
        #     raise NotImplementedError("writing data to text file only"+
        #                               "supported for tabulated_nk and"+
        #                               "tabulted_n data.")

        if self.extension == '.txt':
            delimiter = "\t"
        elif self.extension == '.csv':
            delimiter = ","
        data = multi_key(data_dict, {'data', 'Data'})
        data = _str_table_to_numeric(data)
        np.savetxt(self.file_path, data,
                   delimiter=delimiter,
                   header=header,
                   fmt="%.8f")


    def _write_yaml_file(self) -> None:
        """
        writer for .yml files
        """

        pop_keys = []
        for key in self.file_dict:
            if self.file_dict[key] == "":
                pop_keys.append(key)
        for key in pop_keys:
            self.file_dict.pop(key)
        pop_dataset = []

        for ids, dataset in enumerate(self.file_dict['Datasets']):
            if ("constant" in dataset['DataType'] and
                    self.ignore_constant):
                pop_dataset.append(ids)
        for pop_id in pop_dataset:
            self.file_dict['Datasets'].pop(pop_id)
            # if isinstance(dataset['data'], np.ndarray):
            #     string_array = np.array2string(dataset['data'])
            #     no_brackets = re.sub(r'[\[\]]', '', string_array)
            #     no_indent = re.sub(r'\n ', r"\n", no_brackets)
            #     dataset['data'] = no_indent
            #if isinstance(dataset['coefficients'], )

        yaml_dict = {}
        for key in self.file_dict['MetaData']:
            if key in Writer.KEY_ALIASES:
                md = self.file_dict['MetaData'][key]
                yaml_dict[Writer.KEY_ALIASES[key]] = md
            else:
                yaml_dict[key] = md

        yaml_dict['DATA'] = self.file_dict['Datasets']


        if self.use_rii_aliases:
            yaml_datasets = []
            for dataset in yaml_dict['DATA']:

                yaml_dataset = {}
                for key in dataset:
                    if key in {"SpectrumType", "Unit", "Yields"}:
                        continue
                    value = dataset[key]
                    if value in Writer.RII_ALIASES:
                        value = Writer.RII_ALIASES[value]
                    if key in Writer.RII_ALIASES:
                        yaml_dataset[Writer.RII_ALIASES[key]] = value
                    else:
                        yaml_dataset[key] = value
                yaml_datasets.append(yaml_dataset)
            yaml_dict['DATA'] = yaml_datasets
        specs = yaml_dict.pop('SPECS')

        if len(specs) > 0:
            spec_order = ['n_absolute',
                          'wavelength_vacuum',
                          'film_thickness',
                          'substrate',
                          'temperature',
                          'pressure',
                          'deposition_temperature',
                          'direction']
            yaml_spec: Any = CommentedMap()
            for spec_key in spec_order:
                for key, val in specs.items():
                    if spec_key == key:
                        yaml_spec[spec_key] = val
            yaml_dict['SPECS'] = yaml_spec

        write_yaml_file(self.file_path, yaml_dict)
