"""
Enum Definitions
"""

from enum import Enum, StrEnum
from typing import TypeVar, overload

import autosar.base as ar_base
import autosar.xml.exception as ar_exception


class ApiPrinciple(StrEnum):
    """API allocation principle for basic software services.

    .. XML Mapping:
       AR:API-PRINCIPLE-ENUM--SIMPLE
    """

    COMMON = "COMMON"
    PER_EXECUTABLE = "PER-EXECUTABLE"


class ArgumentDirection(StrEnum):
    """Direction of an operation argument (``IN``, ``OUT``, or ``INOUT``).

    .. XML Mapping:
       AR:ARGUMENT-DIRECTION-ENUM--SIMPLE
    """

    IN = "IN"
    INOUT = "INOUT"
    OUT = "OUT"


class ArrayImplPolicy(StrEnum):
    """RTE C code implementation policy for variable-size array payloads.

    .. XML Mapping:
       AR:ARRAY-IMPL-POLICY-ENUM--SIMPLE
    """

    PAYLOAD_AS_ARRAY = "PAYLOAD-AS-ARRAY"
    PAYLOAD_AS_POINTER_TO_ARRAY = "PAYLOAD-AS-POINTER-TO-ARRAY"


class ArraySizeHandling(StrEnum):
    """Strategy for representing array size metadata in variable-size arrays.

    .. XML Mapping:
       AR:ARRAY-SIZE-HANDLING-ENUM--SIMPLE
    """

    ALL_INDICES_DIFFERENT_ARRAY_SIZE = "ALL-INDICES-DIFFERENT-ARRAY-SIZE"
    ALL_INDICES_SAME_ARRAY_SIZE = "ALL-INDICES-SAME-ARRAY-SIZE"
    INHERITED_FROM_ARRAY_ELEMENT_TYPE_SIZE = "INHERITED-FROM-ARRAY-ELEMENT-TYPE-SIZE"


class ArraySizeSemantics(StrEnum):
    """Whether an array data type has fixed or variable length.

    .. XML Mapping:
       AR:ARRAY-SIZE-SEMANTICS-ENUM--SIMPLE
    """

    FIXED_SIZE = "FIXED-SIZE"
    VARIABLE_SIZE = "VARIABLE-SIZE"


class BaseTypeEncoding(StrEnum):
    """Standardized :class:`~autosar.xml.element.SwBaseType` value encodings per ``[TPS_SWCT_01845]``.

    Subclasses ``StrEnum`` so members interoperate directly with raw or custom encoding strings.

    .. XML Mapping:
       AR:BASE-TYPE-ENCODING-STRING--SIMPLE
    """

    NONE = "NONE"
    UNSIGNED = "NONE"
    ONES_COMPLEMENT = "1C"
    TWOS_COMPLEMENT = "2C"
    SIGN_MAGNITUDE = "SM"
    BCD_PACKED = "BCD-P"
    BCD_UNPACKED = "BCD-UP"
    DSP_FRACTIONAL = "DSP-FRACTIONAL"
    IEEE754 = "IEEE754"
    ISO_8859_1 = "ISO-8859-1"
    ISO_8859_2 = "ISO-8859-2"
    WINDOWS_1252 = "WINDOWS-1252"
    UTF_8 = "UTF-8"
    UTF_16 = "UTF-16"
    UCS_2 = "UCS-2"
    VOID = "VOID"
    BOOLEAN = "BOOLEAN"


class ByteOrder(StrEnum):
    """Byte ordering (endianness) for multi-byte data types.

    Uses developer-friendly names (``BIG_ENDIAN``, ``LITTLE_ENDIAN``) mapped to the
    AUTOSAR XML literals ``MOST-SIGNIFICANT-BYTE-FIRST`` and ``MOST-SIGNIFICANT-BYTE-LAST``.

    .. XML Mapping:
       BYTE-ORDER-ENUM
    """

    BIG_ENDIAN = "MOST-SIGNIFICANT-BYTE-FIRST"
    LITTLE_ENDIAN = "MOST-SIGNIFICANT-BYTE-LAST"
    OPAQUE = "OPAQUE"


class CalibrationAxisCategory(StrEnum):
    """Axis category for calibration curves and maps.

    Serializes to the canonical underscore XML literals (e.g. ``STD_AXIS``) while
    accepting legacy hyphenated literals (e.g. ``STD-AXIS``) when reading.

    .. XML Mapping:
       AR:CALPRM-AXIS-CATEGORY-ENUM--SIMPLE
    """

    COM_AXIS = "COM_AXIS"
    FIX_AXIS = "FIX_AXIS"
    RES_AXIS = "RES_AXIS"
    STD_AXIS = "STD_AXIS"

    @classmethod
    def _missing_(cls, value: object):
        if isinstance(value, str):
            normalized = value.replace("-", "_")
            for member in cls:
                if member.value == normalized:
                    return member
        return None


class CallPoint(Enum):
    """Internal selector differentiating synchronous and asynchronous server call points."""

    ASYNC = 0
    SYNC = 1


class CompuScaleContent(Enum):
    """Internal selector differentiating content variants inside a ``CompuScale``."""

    NONE = 0      # No content
    CONSTANT = 1  # Content is AR:COMPU-SCALE-CONSTANT-CONTENTS
    RATIONAL = 2  # Content is COMPU-SCALE-RATIONAL-FORMULA


class DataFilterType(StrEnum):
    """Filtering algorithm applied to received sender/receiver data elements.

    .. XML Mapping:
       DATA-FILTER-TYPE-ENUM--SIMPLE
    """

    ALWAYS = "ALWAYS"
    MASKED_NEW_DIFFERS_MASKED_OLD = "MASKED-NEW-DIFFERS-MASKED-OLD"
    MASKED_NEW_DIFFERS_X = "MASKED-NEW-DIFFERS-X"
    MASKED_NEW_EQUALS_X = "MASKED-NEW-EQUALS-X"
    NEVER = "NEVER"
    NEW_IS_OUTSIDE = "NEW-IS-OUTSIDE"
    NEW_IS_WITHIN = "NEW-IS-WITHIN"
    ONE_EVERY_N = "ONE-EVERY-N"


class DataTransformationErrorHandling(StrEnum):
    """Whether a port exposes data-transformer error handling to the SWC.

    .. XML Mapping:
       DATA-TRANSFORMATION-ERROR-HANDLING-ENUM--SIMPLE
    """

    NO_TRANSFORMER_ERROR_HANDLING = "NO-TRANSFORMER-ERROR-HANDLING"
    TRANSFORMER_ERROR_HANDLING = "TRANSFORMER-ERROR-HANDLING"


class DataTransformationStatusForwarding(StrEnum):
    """Whether a port forwards data-transformer status information.

    .. XML Mapping:
       DATA-TRANSFORMATION-STATUS-FORWARDING-ENUM--SIMPLE
    """

    NO_TRANSFORMER_STATUS_FORWARDING = "NO-TRANSFORMER-STATUS-FORWARDING"
    TRANSFORMER_STATUS_FORWARDING = "TRANSFORMER-STATUS-FORWARDING"


class DiagnosticAudience(StrEnum):
    """Target diagnostic audience classification for service needs.

    .. XML Mapping:
       DIAGNOSTIC-AUDIENCE-ENUM--SIMPLE
    """

    AFTERMARKET = "AFTERMARKET"
    AFTER_SALES = "AFTER-SALES"
    DEVELOPMENT = "DEVELOPMENT"
    MANUFACTURING = "MANUFACTURING"
    SUPPLIER = "SUPPLIER"


class DiagnosticClearDtcNotification(StrEnum):
    """Timing of DTC clear notifications relative to clearing.

    .. XML Mapping:
       DIAGNOSTIC-CLEAR-DTC-NOTIFICATION-ENUM--SIMPLE
    """

    START = "START"
    FINISH = "FINISH"


class DiagnosticDenominatorCondition(StrEnum):
    """OBD IUMPR denominator condition.

    Accepts both ``"500-MILES"`` and the schema-prefixed ``"-500-MILES"`` when reading.

    .. XML Mapping:
       DIAGNOSTIC-DENOMINATOR-CONDITION-ENUM--SIMPLE
    """

    COLDSTART = "COLDSTART"
    EVAP = "EVAP"
    EVAP_PURGE_FLOW = "EVAPPURGEFLOW"
    CONDITION_500_MILES = "-500-MILES"
    INDIVIDUAL = "INDIVIDUAL"
    OBD = "OBD"
    CSERS = "CSERS"

    @classmethod
    def _missing_(cls, value: object):
        if value == "500-MILES":
            return cls.CONDITION_500_MILES
        return None


class DiagnosticIndicatorType(StrEnum):
    """Warning indicator lamp behavior requested by a diagnostic event.

    .. XML Mapping:
       DIAGNOSTIC-INDICATOR-TYPE-ENUM--SIMPLE
    """

    AMBER_WARNING = "AMBER-WARNING"
    MALFUNCTION = "MALFUNCTION"
    PROTECT_LAMP = "PROTECT-LAMP"
    RED_STOP_LAMP = "RED-STOP-LAMP"
    WARNING = "WARNING"


class DiagnosticProcessingStyle(StrEnum):
    """Synchronous vs. asynchronous processing style for diagnostic callbacks.

    .. XML Mapping:
       DIAGNOSTIC-PROCESSING-STYLE-ENUM--SIMPLE
    """

    PROCESSING_STYLE_ASYNCHRONOUS = "PROCESSING-STYLE-ASYNCHRONOUS"
    PROCESSING_STYLE_ASYNCHRONOUS_WITH_ERROR = "PROCESSING-STYLE-ASYNCHRONOUS-WITH-ERROR"
    PROCESSING_STYLE_SYNCHRONOUS = "PROCESSING-STYLE-SYNCHRONOUS"


class DiagnosticRoutineType(StrEnum):
    """Processing model for a diagnostic routine service.

    .. XML Mapping:
       DIAGNOSTIC-ROUTINE-TYPE-ENUM--SIMPLE
    """

    ASYNCHRONOUS = "ASYNCHRONOUS"
    SYNCHRONOUS = "SYNCHRONOUS"


class DiagnosticServiceRequestCallbackType(StrEnum):
    """Callback signature style for diagnostic service requests.

    .. XML Mapping:
       DIAGNOSTIC-SERVICE-REQUEST-CALLBACK-TYPE-ENUM--SIMPLE
    """

    REQUEST_CALLBACK_TYPE_MANUFACTURER = "REQUEST-CALLBACK-TYPE-MANUFACTURER"
    REQUEST_CALLBACK_TYPE_SUPPLIER = "REQUEST-CALLBACK-TYPE-SUPPLIER"


class DiagnosticValueAccess(StrEnum):
    """Access policy for diagnostic value data elements.

    .. XML Mapping:
       DIAGNOSTIC-VALUE-ACCESS-ENUM--SIMPLE
    """

    READ_ONLY = "READ-ONLY"
    READ_WRITE = "READ-WRITE"
    WRITE_ONLY = "WRITE-ONLY"


class DtcKind(StrEnum):
    """Diagnostic Trouble Code (DTC) classification (emission vs. non-emission related).

    .. XML Mapping:
       AR:DTC-KIND-ENUM--SIMPLE
    """

    EMISSION_RELATED_DTC = "EMISSION-RELATED-DTC"
    NON_EMMISSION_RELATED_DTC = "NON-EMMISSION-RELATED-DTC"


class DisplayPresentation(StrEnum):
    """Display presentation style (continuous vs. discrete) for measurement tools.

    .. XML Mapping:
       DISPLAY-PRESENTATION-ENUM
    """

    CONTINUOUS = "PRESENTATION-CONTINUOUS"
    DISCRETE = "PRESENTATION-DISCRETE"


class EmphasisFont(StrEnum):
    """Font family style for formatted documentation text.

    .. XML Mapping:
       E-ENUM-FONT--SIMPLE
    """

    DEFAULT = "DEFAULT"
    MONO = "MONO"


class EmphasisType(StrEnum):
    """Visual emphasis style for formatted documentation text.

    .. XML Mapping:
       E-ENUM--SIMPLE
    """

    BOLD = "BOLD"
    BOLDITALIC = "BOLDITALIC"
    ITALIC = "ITALIC"
    PLAIN = "PLAIN"


class EventAcceptanceStatus(StrEnum):
    """Initial acceptance state of a diagnostic event.

    .. XML Mapping:
       EVENT-ACCEPTANCE-STATUS-ENUM--SIMPLE
    """

    EVENT_ACCEPTANCE_DISABLED = "EVENT-ACCEPTANCE-DISABLED"
    EVENT_ACCEPTANCE_ENABLED = "EVENT-ACCEPTANCE-ENABLED"


class Float(StrEnum):
    """Floating-point representation format in documentation and measurement metadata.

    .. XML Mapping:
       FLOAT-ENUM--SIMPLE
    """

    FLOAT = "FLOAT"
    NO_FLOAT = "NO-FLOAT"


class HandleInvalid(StrEnum):
    """RTE handling strategy when an invalid value is received on a port.

    .. XML Mapping:
       HANDLE-INVALID-ENUM--SIMPLE
    """

    DONT_INVALIDATE = "DONT-INVALIDATE"
    EXTERNAL_REPLACEMENT = "EXTERNAL-REPLACEMENT"
    KEEP = "KEEP"
    REPLACE = "REPLACE"


class HandleOutOfRange(StrEnum):
    """RTE handling strategy when a value violates its ``DataConstraint`` range.

    .. XML Mapping:
       HANDLE-OUT-OF-RANGE-ENUM--SIMPLE
    """

    DEFAULT = "DEFAULT"
    EXTERNAL_REPLACEMENT = "EXTERNAL-REPLACEMENT"
    IGNORE = "IGNORE"
    INVALID = "INVALID"
    NONE = "NONE"
    SATURATE = "SATURATE"


class HandleOutOfRangeStatus(StrEnum):
    """Return status behavior when an out-of-range value is detected.

    .. XML Mapping:
       HANDLE-OUT-OF-RANGE-STATUS-ENUM--SIMPLE
    """

    INDICATE = "INDICATE"
    SILENT = "SILENT"


class HandleTerminationAndRestart(StrEnum):
    """Component lifecycle behavior upon partition termination or restart.

    Marked ``removed`` in AUTOSAR R23-11 (schema 52), retained for R19-11 through R22-11
    compatibility.

    .. XML Mapping:
       HANDLE-TERMINATION-AND-RESTART-ENUM--SIMPLE
    """

    CAN_BE_TERMINATED = "CAN-BE-TERMINATED"
    CAN_BE_TERMINATED_AND_RESTARTED = "CAN-BE-TERMINATED-AND-RESTARTED"
    NO_SUPPORT = "NO-SUPPORT"


class HandleTimeout(StrEnum):
    """RTE handling strategy when a receiver alive timeout expires.

    .. XML Mapping:
       HANDLE-TIMEOUT-ENUM--SIMPLE
    """

    NONE = "NONE"
    REPLACE = "REPLACE"
    REPLACE_BY_TIMEOUT_SUBSTITUTION_VALUE = "REPLACE-BY-TIMEOUT-SUBSTITUTION-VALUE"


class IdentifiableSubTypes(StrEnum):
    """AUTOSAR ``DEST`` attribute values identifying target element subtypes in XML references.

    .. XML Mapping:
       IDENTIFIABLE--SUBTYPES-ENUM
    """

    ABSTRACT_IMPLEMENTATION_DATA_TYPE = "ABSTRACT-IMPLEMENTATION-DATA-TYPE"
    ABSTRACT_IMPLEMENTATION_DATA_TYPE_ELEMENT = "ABSTRACT-IMPLEMENTATION-DATA-TYPE-ELEMENT"
    ABSTRACT_PROVIDED_PORT_PROTOTYPE = "ABSTRACT-PROVIDED-PORT-PROTOTYPE"
    ABSTRACT_REQUIRED_PORT_PROTOTYPE = "ABSTRACT-REQUIRED-PORT-PROTOTYPE"
    APPLICATION_ARRAY_DATA_TYPE = "APPLICATION-ARRAY-DATA-TYPE"
    APPLICATION_ARRAY_ELEMENT = "APPLICATION-ARRAY-ELEMENT"
    APPLICATION_COMPOSITE_DATA_TYPE = "APPLICATION-COMPOSITE-DATA-TYPE"
    APPLICATION_COMPOSITE_ELEMENT_DATA_PROTOTYPE = "APPLICATION-COMPOSITE-ELEMENT-DATA-PROTOTYPE"
    APPLICATION_DATA_TYPE = "APPLICATION-DATA-TYPE"
    APPLICATION_DEFERRED_DATA_TYPE = "APPLICATION-DEFERRED-DATA-TYPE"
    APPLICATION_ERROR = "APPLICATION-ERROR"
    APPLICATION_PRIMITIVE_DATA_TYPE = "APPLICATION-PRIMITIVE-DATA-TYPE"
    APPLICATION_RECORD_DATA_TYPE = "APPLICATION-RECORD-DATA-TYPE"
    APPLICATION_RECORD_ELEMENT = "APPLICATION-RECORD-ELEMENT"
    APPLICATION_SW_COMPONENT_TYPE = "APPLICATION-SW-COMPONENT-TYPE"
    AR_PACKAGE = "AR-PACKAGE"
    ARGUMENT_DATA_PROTOTYPE = "ARGUMENT-DATA-PROTOTYPE"
    ASYNCHRONOUS_SERVER_CALL_POINT = "ASYNCHRONOUS-SERVER-CALL-POINT"
    ASYNCHRONOUS_SERVER_CALL_RESULT_POINT = "ASYNCHRONOUS-SERVER-CALL-RESULT-POINT"
    ASYNCHRONOUS_SERVER_CALL_RETURNS_EVENT = "ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT"
    AUTOSAR_DATA_PROTOTYPE = "AUTOSAR-DATA-PROTOTYPE"
    AUTOSAR_DATA_TYPE = "AUTOSAR-DATA-TYPE"
    BACKGROUND_EVENT = "BACKGROUND-EVENT"
    BSW_MODULE_ENTRY = "BSW-MODULE-ENTRY"
    CLIENT_SERVER_INTERFACE = "CLIENT-SERVER-INTERFACE"
    CLIENT_SERVER_OPERATION = "CLIENT-SERVER-OPERATION"
    COMPLEX_DEVICE_DRIVER_SW_COMPONENT_TYPE = "COMPLEX-DEVICE-DRIVER-SW-COMPONENT-TYPE"
    COMPOSITION_SW_COMPONENT_TYPE = "COMPOSITION-SW-COMPONENT-TYPE"
    COMPU_METHOD = "COMPU-METHOD"
    CONSTANT_SPECIFICATION = "CONSTANT-SPECIFICATION"
    CONSTANT_SPECIFICATION_MAPPING_SET = "CONSTANT-SPECIFICATION-MAPPING-SET"
    DATA_CONSTR = "DATA-CONSTR"
    DATA_PROTOTYPE = "DATA-PROTOTYPE"
    DATA_RECEIVE_ERROR_EVENT = "DATA-RECEIVE-ERROR-EVENT"
    DATA_RECEIVED_EVENT = "DATA-RECEIVED-EVENT"
    DATA_SEND_COMPLETED_EVENT = "DATA-SEND-COMPLETED-EVENT"
    DATA_TYPE_MAPPING_SET = "DATA-TYPE-MAPPING-SET"
    DATA_WRITE_COMPLETED_EVENT = "DATA-WRITE-COMPLETED-EVENT"
    DIAGNOSTIC_EVENT_NEEDS = "DIAGNOSTIC-EVENT-NEEDS"
    DIAGNOSTIC_VALUE_NEEDS = "DIAGNOSTIC-VALUE-NEEDS"
    ECU_ABSTRACTION_SW_COMPONENT_TYPE = "ECU-ABSTRACTION-SW-COMPONENT-TYPE"
    E2E_PROFILE_COMPATIBILITY_PROPS = "E-2-E-PROFILE-COMPATIBILITY-PROPS"
    EXCLUSIVE_AREA = "EXCLUSIVE-AREA"
    EXCLUSIVE_AREA_NESTING_ORDER = "EXCLUSIVE-AREA-NESTING-ORDER"
    EXTERNAL_TRIGGER_OCCURRED_EVENT = "EXTERNAL-TRIGGER-OCCURRED-EVENT"
    FUNCTION_INHIBITION_NEEDS = "FUNCTION-INHIBITION-NEEDS"
    IMPLEMENTATION_DATA_TYPE = "IMPLEMENTATION-DATA-TYPE"
    IMPLEMENTATION_DATA_TYPE_ELEMENT = "IMPLEMENTATION-DATA-TYPE-ELEMENT"
    INIT_EVENT = "INIT-EVENT"
    INTERNAL_TRIGGER_OCCURRED_EVENT = "INTERNAL-TRIGGER-OCCURRED-EVENT"
    INTERNAL_TRIGGERING_POINT = "INTERNAL-TRIGGERING-POINT"
    MODE_DECLARATION = "MODE-DECLARATION"
    MODE_DECLARATION_GROUP = "MODE-DECLARATION-GROUP"
    MODE_DECLARATION_GROUP_PROTOTYPE = "MODE-DECLARATION-GROUP-PROTOTYPE"
    MODE_SWITCH_INTERFACE = "MODE-SWITCH-INTERFACE"
    MODE_SWITCH_POINT = "MODE-SWITCH-POINT"
    MODE_SWITCHED_ACK_EVENT = "MODE-SWITCHED-ACK-EVENT"
    NV_BLOCK_SW_COMPONENT_TYPE = "NV-BLOCK-SW-COMPONENT-TYPE"
    NV_DATA_INTERFACE = "NV-DATA-INTERFACE"
    OPERATION_INVOKED_EVENT = "OPERATION-INVOKED-EVENT"
    OS_TASK_EXECUTION_EVENT = "OS-TASK-EXECUTION-EVENT"
    P_PORT_PROTOTYPE = "P-PORT-PROTOTYPE"
    PARAMETER_DATA_PROTOTYPE = "PARAMETER-DATA-PROTOTYPE"
    PARAMETER_INTERFACE = "PARAMETER-INTERFACE"
    PER_INSTANCE_MEMORY = "PER-INSTANCE-MEMORY"
    PHYSICAL_DIMENSION = "PHYSICAL-DIMENSION"
    PORT_GROUP = "PORT-GROUP"
    PORT_PROTOTYPE = "PORT-PROTOTYPE"
    PR_PORT_PROTOTYPE = "PR-PORT-PROTOTYPE"
    R_PORT_PROTOTYPE = "R-PORT-PROTOTYPE"
    RUNNABLE_ENTITY = "RUNNABLE-ENTITY"
    SENDER_RECEIVER_INTERFACE = "SENDER-RECEIVER-INTERFACE"
    SENSOR_ACTUATOR_SW_COMPONENT_TYPE = "SENSOR-ACTUATOR-SW-COMPONENT-TYPE"
    SERVICE_PROXY_SW_COMPONENT_TYPE = "SERVICE-PROXY-SW-COMPONENT-TYPE"
    SERVICE_SW_COMPONENT_TYPE = "SERVICE-SW-COMPONENT-TYPE"
    SUPERVISED_ENTITY_CHECKPOINT_NEEDS = "SUPERVISED-ENTITY-CHECKPOINT-NEEDS"
    SW_ADDR_METHOD = "SW-ADDR-METHOD"
    SW_BASE_TYPE = "SW-BASE-TYPE"
    SW_COMPONENT_PROTOTYPE = "SW-COMPONENT-PROTOTYPE"
    SWC_IMPLEMENTATION = "SWC-IMPLEMENTATION"
    SWC_INTERNAL_BEHAVIOR = "SWC-INTERNAL-BEHAVIOR"
    SWC_MODE_MANAGER_ERROR_EVENT = "SWC-MODE-MANAGER-ERROR-EVENT"
    SWC_MODE_SWITCH_EVENT = "SWC-MODE-SWITCH-EVENT"
    TIMING_EVENT = "TIMING-EVENT"
    TRANSFORMER_HARD_ERROR_EVENT = "TRANSFORMER-HARD-ERROR-EVENT"
    TRIGGER = "TRIGGER"
    TRIGGER_INTERFACE = "TRIGGER-INTERFACE"
    UNIT = "UNIT"
    VARIABLE_ACCESS = "VARIABLE-ACCESS"
    VARIABLE_DATA_PROTOTYPE = "VARIABLE-DATA-PROTOTYPE"


class IntervalType(StrEnum):
    """Whether a constraint or scale limit bound is ``OPEN`` or ``CLOSED``.

    .. XML Mapping:
       INTERVAL-TYPE-ENUM--SIMPLE
    """

    CLOSED = "CLOSED"
    OPEN = "OPEN"


class KeepWithPrevious(StrEnum):
    """Pagination hint controlling whether a documentation block stays with the previous block.

    .. XML Mapping:
       AR:KEEP-WITH-PREVIOUS-ENUM--SIMPLE
    """

    KEEP = "KEEP"
    NO_KEEP = "NO-KEEP"


class Language(StrEnum):
    """ISO language codes for multilingual AUTOSAR documentation text.

    .. XML Mapping:
       AR:L-ENUM--SIMPLE
    """

    AA = "AA"  # Afar
    AB = "AB"  # Abkhazian
    AF = "AF"  # Afrikaans
    AM = "AM"  # Amharic
    AR = "AR"  # Arabic
    AS = "AS"  # Assamese
    AY = "AY"  # Aymara
    AZ = "AZ"  # Azerbaijani
    BA = "BA"  # Bashkir
    BE = "BE"  # Byelorussian
    BG = "BG"  # Bulgarian
    BH = "BH"  # Bihari
    BI = "BI"  # Bislama
    BN = "BN"  # Bengali
    BO = "BO"  # Tibetian
    BR = "BR"  # Breton
    CA = "CA"  # Catalan
    CO = "CO"  # Corsican
    CS = "CS"  # Czech
    CY = "CY"  # Welsh
    DA = "DA"  # Danish
    DE = "DE"  # German
    DZ = "DZ"  # Bhutani
    EL = "EL"  # Greek
    EN = "EN"  # English
    EO = "EO"  # Esperanto
    ES = "ES"  # Spanish
    ET = "ET"  # Estonian
    EU = "EU"  # Basque
    FA = "FA"  # Persian
    FI = "FI"  # Finnish
    FJ = "FJ"  # Fiji
    FO = "FO"  # Faeroese
    FOR_ALL = "FOR-ALL"  # All languages
    FR = "FR"  # French
    FY = "FY"  # Frisian
    GA = "GA"  # Irish
    GD = "GD"  # Scots Gaelic
    GL = "GL"  # Galician
    GN = "GN"  # Guarani
    GU = "GU"  # Gjarati
    HA = "HA"  # Hausa
    HI = "HI"  # Hindi
    HR = "HR"  # Croatian
    HU = "HU"  # Hungarian
    HY = "HY"  # Armenian
    IA = "IA"  # Interlingua
    IE = "IE"  # Interlingue
    IK = "IK"  # Inupiak
    IN = "IN"  # Indonesian
    IS = "IS"  # Icelandic
    IT = "IT"  # Italian
    IW = "IW"  # Hebrew
    JA = "JA"  # Japanese
    JI = "JI"  # Yiddish
    JW = "JW"  # Javanese
    KA = "KA"  # Georgian
    KK = "KK"  # Kazakh
    KL = "KL"  # Greenlandic
    KM = "KM"  # Cambodian
    KN = "KN"  # Kannada
    KO = "KO"  # Korean
    KS = "KS"  # Kashmiri
    KU = "KU"  # Kurdish
    KY = "KY"  # Kirghiz
    LA = "LA"  # Latin
    LN = "LN"  # Lingala
    LO = "LO"  # Laothian
    LT = "LT"  # Lithuanian
    LV = "LV"  # Lavian, Lettish
    MG = "MG"  # Malagasy
    MI = "MI"  # Maori
    MK = "MK"  # Macedonian
    ML = "ML"  # Malayalam
    MN = "MN"  # Mongolian
    MO = "MO"  # Moldavian
    MR = "MR"  # Marathi
    MS = "MS"  # Malay
    MT = "MT"  # Maltese
    MY = "MY"  # Burmese
    NA = "NA"  # Nauru
    NE = "NE"  # Nepali
    NL = "NL"  # Dutch
    NO = "NO"  # Norwegian
    OC = "OC"  # Occitan
    OM = "OM"  # (Afan) Oromo
    OR = "OR"  # Oriya
    PA = "PA"  # Punjabi
    PL = "PL"  # Polish
    PS = "PS"  # Pashto, Pushto
    PT = "PT"  # Portuguese
    QU = "QU"  # Quechua
    RM = "RM"  # Rhaeto-Romance
    RN = "RN"  # Kirundi
    RO = "RO"  # Romanian
    RU = "RU"  # Russian
    RW = "RW"  # Kinyarwanda
    SA = "SA"  # Sanskrit
    SD = "SD"  # Sindhi
    SG = "SG"  # Sangro
    SH = "SH"  # Serbo-Croatian
    SI = "SI"  # Singhalese
    SK = "SK"  # Slovak
    SL = "SL"  # Slovenian
    SM = "SM"  # Samoan
    SN = "SN"  # Shona
    SO = "SO"  # Somali
    SQ = "SQ"  # Albanian
    SR = "SR"  # Serbian
    SS = "SS"  # Siswati
    ST = "ST"  # Sesotho
    SU = "SU"  # Sundanese
    SV = "SV"  # Swedish
    SW = "SW"  # Swahili
    TA = "TA"  # Tamil
    TE = "TE"  # Tegulu
    TG = "TG"  # Tajik
    TH = "TH"  # Thai
    TI = "TI"  # Tigrinya
    TK = "TK"  # Turkmen
    TL = "TL"  # Tagalog
    TN = "TN"  # Setswana
    TO = "TO"  # Tonga
    TR = "TR"  # Turkish
    TS = "TS"  # Tsonga
    TT = "TT"  # Tatar
    TW = "TW"  # Twi
    UK = "UK"  # Ukrainian
    UR = "UR"  # Urdu
    UZ = "UZ"  # Uzbek
    VI = "VI"  # Vietnamese
    VO = "VO"  # Volapuk
    WO = "WO"  # Wolof
    XH = "XH"  # Xhosa
    YO = "YO"  # Yoruba
    ZH = "ZH"  # Chinese
    ZU = "ZU"  # Zulu


class MaxCommMode(StrEnum):
    """Maximum communication mode requested by a ComM user.

    .. XML Mapping:
       MAX-COMM-MODE-ENUM--SIMPLE
    """

    FULL = "FULL"
    NONE = "NONE"
    SILENT = "SILENT"


class ModeAccess(Enum):
    """Internal selector for mode-access vs. mode-switch points on a runnable."""

    ACCESS = 0
    SWITCH = 1


class ModeActivationKind(StrEnum):
    """Mode transition trigger point (``ON_ENTRY``, ``ON_EXIT``, or ``ON_TRANSITION``).

    .. XML Mapping:
       AR:MODE-ACTIVATION-KIND--SIMPLE
    """

    ON_ENTRY = "ON-ENTRY"
    ON_EXIT = "ON-EXIT"
    ON_TRANSITION = "ON-TRANSITION"


class ModeErrorReactionPolicy(StrEnum):
    """RTE error reaction policy when a mode switch fails.

    .. XML Mapping:
       AR:MODE-ERROR-REACTION-POLICY-ENUM--SIMPLE
    """

    DEFAULT_MODE = "DEFAULT-MODE"
    LAST_MODE = "LAST-MODE"


class Monotony(StrEnum):
    """Required monotonicity property of a calibration axis.

    .. XML Mapping:
       AR:MONOTONY-ENUM--SIMPLE
    """

    DECREASING = "DECREASING"
    INCREASING = "INCREASING"
    MONOTONOUS = "MONOTONOUS"
    NO_MONOTONY = "NO-MONOTONY"
    STRICTLY_DECREASING = "STRICTLY-DECREASING"
    STRICTLY_INCREASING = "STRICTLY-INCREASING"
    STRICT_MONOTONOUS = "STRICT-MONOTONOUS"


class NvBlockNeedsReliability(StrEnum):
    """Reliability level required for non-volatile memory blocks.

    .. XML Mapping:
       AR:NV-BLOCK-NEEDS-RELIABILITY-ENUM--SIMPLE
    """

    ERROR_CORRECTION = "ERROR-CORRECTION"
    ERROR_DETECTION = "ERROR-DETECTION"
    NO_PROTECTION = "NO-PROTECTION"


class NvBlockNeedsWritingPriority(StrEnum):
    """Write scheduling priority for non-volatile memory blocks.

    .. XML Mapping:
       AR:NV-BLOCK-NEEDS-WRITING-PRIORITY-ENUM--SIMPLE
    """

    HIGH = "HIGH"
    LOW = "LOW"
    MEDIUM = "MEDIUM"


class OperationCycleType(StrEnum):
    """Type of diagnostic operation cycle.

    .. XML Mapping:
       OPERATION-CYCLE-TYPE-ENUM--SIMPLE
    """

    IGNITION = "IGNITION"
    OBD_DCY = "OBD-DCY"
    OTHER = "OTHER"
    POWER = "POWER"
    TIME = "TIME"
    WARMUP = "WARMUP"


class ObdRatioConnectionKind(StrEnum):
    """Connection kind for OBD IUMPR ratio calculations.

    .. XML Mapping:
       OBD-RATIO-CONNECTION-KIND-ENUM--SIMPLE
    """

    API_USE = "API-USE"
    OBSERVER = "OBSERVER"


class PackageRole(Enum):
    """Built-in semantic package roles used by :class:`~autosar.xml.workspace.Namespace`."""

    APPLICATION_DATA_TYPE = 0
    BASE_TYPE = 1
    COMPONENT_TYPE = 2
    COMPU_METHOD = 3
    DATA_CONSTRAINT = 4
    IMPLEMENTATION_DATA_TYPE = 5
    MODE_DECLARATION = 6
    PORT_INTERFACE = 7
    UNIT = 8
    CONSTANT = 9


class PageBreak(StrEnum):
    """Page-break hint for formatted documentation chapters.

    .. XML Mapping:
       AR:CHAPTER-ENUM-BREAK--SIMPLE
    """

    BREAK = "BREAK"
    NO_BREAK = "NO-BREAK"


class PageWide(StrEnum):
    """Page-width layout hint for tables and figures in documentation.

    .. XML Mapping:
       AR:PGWIDE-ENUM--SIMPLE
    """

    NO_PGWIDE = "NO-PGWIDE"
    PGWIDE = "PGWIDE"


class PortAccess(Enum):
    """Internal selector for explicit, implicit, or queued port access modes."""

    EXPLICIT = 0
    IMPLICIT = 1


class ReadResult(Enum):
    """Internal selector for explicit read return semantics (by value vs. by argument)."""

    BY_ARGUMENT = 0
    BY_VALUE = 1


class RamBlockStatusControl(StrEnum):
    """Ownership of NvM RAM block validity status (API vs. NvRamManager).

    .. XML Mapping:
       AR:RAM-BLOCK-STATUS-CONTROL-ENUM--SIMPLE
    """

    API = "API"
    NV_RAM_MANAGER = "NV-RAM-MANAGER"


class ReentrancyLevel(StrEnum):
    """Reentrancy classification of a basic software or service interface.

    .. XML Mapping:
       AR:REENTRANCY-LEVEL-ENUM--SIMPLE
    """

    MULTICORE_REENTRANT = "MULTICORE-REENTRANT"
    NON_REENTRANT = "NON-REENTRANT"
    SINGLE_CORE_REENTRANT = "SINGLE-CORE-REENTRANT"


class ReportBehavior(StrEnum):
    """Timing of diagnostic event status reporting relative to initialization.

    .. XML Mapping:
       AR:REPORT-BEHAVIOR-ENUM--SIMPLE
    """

    REPORT_AFTER_INIT = "REPORT-AFTER-INIT"
    REPORT_BEFORE_INIT = "REPORT-BEFORE-INIT"


class RteApiReturnValueProvision(StrEnum):
    """Whether an RTE API returns status codes or ``void``.

    .. XML Mapping:
       AR:RTE-API-RETURN-VALUE-PROVISION-ENUM--SIMPLE
    """

    RETURN_VALUE_PROVIDED = "RETURN-VALUE-PROVIDED"
    NO_RETURN_VALUE_PROVIDED = "NO-RETURN-VALUE-PROVIDED"


class ScaleConstraintValidity(StrEnum):
    """Validity classification of a :class:`~autosar.xml.element.ScaleConstraint` interval.

    .. XML Mapping:
       AR:SCALE-CONSTR-VALIDITY-ENUM--SIMPLE
    """

    NOT_AVAILABLE = "NOT-AVAILABLE"
    NOT_DEFINED = "NOT-DEFINED"
    NOT_VALID = "NOT-VALID"
    VALID = "VALID"


class ServerArgImplPolicy(StrEnum):
    """How a server operation argument is passed in C (by value vs. by reference).

    .. XML Mapping:
       AR:SERVER-ARGUMENT-IMPL-POLICY-ENUM--SIMPLE
    """

    USE_ARGUMENT_TYPE = "USE-ARGUMENT-TYPE"
    # USE_ARRAY_BASED_TYPE --- REMOVED
    USE_VOID = "USE-VOID"


class ServiceDiagnosticRelevance(StrEnum):
    """Diagnostic relevance classification of a service need.

    .. XML Mapping:
       AR:SERVICE-DIAGNOSTIC-RELEVANCE-ENUM--SIMPLE
    """

    IS_NOT_RELEVANT = "IS-NOT-RELEVANT"
    IS_RELEVANT = "IS-RELEVANT"


class ServiceKind(StrEnum):
    """AUTOSAR basic software service provider kind for service ports and needs.

    .. XML Mapping:
       SERVICE-PROVIDER-ENUM--SIMPLE
    """

    ANY_STANDARDIZED = "ANY-STANDARDIZED"
    BASIC_SOFTWARE_MODE_MANAGER = "BASIC-SOFTWARE-MODE-MANAGER"
    COM_MANAGER = "COM-MANAGER"
    CRYPTO_KEY_MANAGEMENT = "CRYPTO-KEY-MANAGEMENT"
    CRYPTO_SERVICE_MANAGER = "CRYPTO-SERVICE-MANAGER"
    DEFAULT_ERROR_TRACER = "DEFAULT-ERROR-TRACER"
    DEVELOPMENT_ERROR_TRACER = "DEVELOPMENT-ERROR-TRACER"
    DIAGNOSTIC_COMMUNICATION_MANAGER = "DIAGNOSTIC-COMMUNICATION-MANAGER"
    DIAGNOSTIC_EVENT_MANAGER = "DIAGNOSTIC-EVENT-MANAGER"
    DIAGNOSTIC_LOG_AND_TRACE = "DIAGNOSTIC-LOG-AND-TRACE"
    ECU_MANAGER = "ECU-MANAGER"
    ERROR_TRACER = "ERROR-TRACER"
    FUNCTION_INHIBITION_MANAGER = "FUNCTION-INHIBITION-MANAGER"
    HARDWARE_TEST_MANAGER = "HARDWARE-TEST-MANAGER"
    INTRUSION_DETECTION_SECURITY_MANAGEMENT = "INTRUSION-DETECTION-SECURITY-MANAGEMENT"
    J1939_DCM = "J-1939-DCM"
    J1939_REQUEST_MANAGER = "J-1939-REQUEST-MANAGER"
    NON_VOLATILE_RAM_MANAGER = "NON-VOLATILE-RAM-MANAGER"
    OPERATING_SYSTEM = "OPERATING-SYSTEM"
    SECURE_ON_BOARD_COMMUNICATION = "SECURE-ON-BOARD-COMMUNICATION"
    SYNC_BASE_TIME_MANAGER = "SYNC-BASE-TIME-MANAGER"
    V2X_FACILITIES = "V-2-X-FACILITIES"
    V2X_MANAGEMENT = "V-2-X-MANAGEMENT"
    VENDOR_SPECIFIC = "VENDOR-SPECIFIC"
    WATCH_DOG_MANAGER = "WATCH-DOG-MANAGER"


class StorageConditionStatus(StrEnum):
    """Status of a diagnostic storage condition.

    .. XML Mapping:
       STORAGE-CONDITION-STATUS-ENUM--SIMPLE
    """

    EVENT_STORAGE_DISABLED = "EVENT-STORAGE-DISABLED"
    EVENT_STORAGE_ENABLED = "EVENT-STORAGE-ENABLED"


class SupportBufferLocking(StrEnum):
    """Whether a port supports RTE buffer locking.

    .. XML Mapping:
       SUPPORT-BUFFER-LOCKING-ENUM--SIMPLE
    """

    DOES_NOT_SUPPORT_BUFFER_LOCKING = "DOES-NOT-SUPPORT-BUFFER-LOCKING"
    SUPPORTS_BUFFER_LOCKING = "SUPPORTS-BUFFER-LOCKING"


class SwCalibrationAccess(StrEnum):
    """Measurement and calibration visibility of a data element or parameter.

    .. XML Mapping:
       AR:SW-CALIBRATION-ACCESS-ENUM--SIMPLE
    """

    NOT_ACCESSIBLE = "NOT-ACCESSIBLE"
    READ_ONLY = "READ-ONLY"
    READ_WRITE = "READ-WRITE"


class SwImplPolicy(StrEnum):
    """C implementation policy for data prototypes (e.g. ``STANDARD``, ``CONST``, ``QUEUED``).

    .. XML Mapping:
       AR:SW-IMPL-POLICY-ENUM
    """

    CONST = "CONST"
    FIXED = "FIXED"
    MEASUREMENT_POINT = "MEASUREMENT-POINT"
    QUEUED = "QUEUED"
    STANDARD = "STANDARD"


class TransmissionMode(StrEnum):
    """Transmission mode selection for communication specifications.

    .. XML Mapping:
       AR:TRANSMISSION-MODE-DEFINITION-ENUM--SIMPLE
    """

    CYCLIC = "CYCLIC"
    CYCLIC_AND_ON_CHANGE = "CYCLIC-AND-ON-CHANGE"
    TRIGGERED = "TRIGGERED"


class TriggerPoint(Enum):
    """Internal selector differentiating internal and external triggering points."""

    EXTERNAL = 0
    INTERNAL = 1


class ValueFormat(Enum):
    """Numeric formatting style (decimal, hexadecimal, binary, scientific) when writing XML."""

    DEFAULT = 0  # Let Python decide the format
    DECIMAL = 1
    HEXADECIMAL = 2
    BINARY = 3
    SCIENTIFIC = 4


class VariableAccessScope(StrEnum):
    """Visibility scope of a runnable variable access.

    .. XML Mapping:
       VARIABLE-ACCESS-SCOPE-ENUM--SIMPLE
    """

    COMMUNICATION_INTER_ECU = "COMMUNICATION-INTER-ECU"
    COMMUNICATION_INTRA_PARTITION = "COMMUNICATION-INTRA-PARTITION"
    INTER_PARTITION_INTRA_ECU = "INTER-PARTITION-INTRA-ECU"


class VerificationStatusIndicationMode(StrEnum):
    """Verification status indication mode for Crypto/SecOC services.

    .. XML Mapping:
       AR:VERIFICATION-STATUS-INDICATION-MODE-ENUM--SIMPLE
    """

    FAILURE_AND_SUCCESS = "FAILURE-AND-SUCCESS"
    FAILURE_ONLY = "FAILURE-ONLY"


########################################

_StrEnumT = TypeVar("_StrEnumT", bound=StrEnum)

# Minimum schema version required for enum values not present in all supported AUTOSAR releases.
_MIN_SCHEMA_VERSIONS: dict[StrEnum, int] = {
    ArrayImplPolicy.PAYLOAD_AS_ARRAY: 49,
    ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY: 49,
    DiagnosticDenominatorCondition.EVAP_PURGE_FLOW: 52,
}


def _check_schema_version(member: StrEnum, schema_version: int, label: str) -> None:
    min_version = _MIN_SCHEMA_VERSIONS.get(member)
    if min_version is not None and schema_version < min_version:
        raise ar_exception.VersionError(f"'{label}'")


@overload
def xml_to_enum(
    enum_type: type[_StrEnumT],
    xml_text: str,
    schema_version: int = ar_base.DEFAULT_SCHEMA_VERSION,
) -> _StrEnumT:
    ...


@overload
def xml_to_enum(
    enum_type: str,
    xml_text: str,
    schema_version: int = ar_base.DEFAULT_SCHEMA_VERSION,
) -> StrEnum:
    ...


def xml_to_enum(
    enum_type: type[StrEnum] | str,
    xml_text: str,
    schema_version: int = ar_base.DEFAULT_SCHEMA_VERSION,
) -> StrEnum:
    """Convert an AUTOSAR XML enumeration literal string to its Python ``StrEnum`` member.

    Args:
        enum_type: Target ``StrEnum`` class (recommended for static typing) or enum class name.
        xml_text: Raw XML literal string (for example ``"FIXED-SIZE"``).
        schema_version: AUTOSAR schema revision used to validate version-restricted values.

    Returns:
        Matching enumeration member.

    Raises:
        KeyError: If ``enum_type`` is unknown or ``xml_text`` is not a valid literal.
        VersionError: If the literal is unsupported in ``schema_version``.
    """
    if isinstance(enum_type, str):
        cls = globals().get(enum_type)
        if not (isinstance(cls, type) and issubclass(cls, StrEnum)):
            raise KeyError(enum_type)
    else:
        cls = enum_type
    try:
        member = cls(xml_text)
    except ValueError as exc:
        raise KeyError(xml_text) from exc
    _check_schema_version(member, schema_version, xml_text)
    return member


def enum_to_xml(enum_item: StrEnum, schema_version: int = ar_base.DEFAULT_SCHEMA_VERSION) -> str:
    """Convert a Python ``StrEnum`` member to its canonical AUTOSAR XML literal string.

    Args:
        enum_item: Enumeration member to serialize.
        schema_version: AUTOSAR schema revision used to validate version-restricted values.

    Returns:
        Canonical XML literal string.

    Raises:
        VersionError: If ``enum_item`` is unsupported in ``schema_version``.
    """
    _check_schema_version(enum_item, schema_version, str(enum_item))
    return enum_item.value


_PACKAGE_ROLE_MAP: dict[str, PackageRole] = {
    "APPLICATION_DATA_TYPE": PackageRole.APPLICATION_DATA_TYPE,
    "ApplicationDataType": PackageRole.APPLICATION_DATA_TYPE,
    "BASE_TYPE": PackageRole.BASE_TYPE,
    "BaseType": PackageRole.BASE_TYPE,
    "COMPONENT_TYPE": PackageRole.COMPONENT_TYPE,
    "ComponentType": PackageRole.COMPONENT_TYPE,
    "COMPU_METHOD": PackageRole.COMPU_METHOD,
    "CompuMethod": PackageRole.COMPU_METHOD,
    "DATA_CONSTRAINT": PackageRole.DATA_CONSTRAINT,
    "DataConstraint": PackageRole.DATA_CONSTRAINT,
    "IMPLEMENTATION_DATA_TYPE": PackageRole.IMPLEMENTATION_DATA_TYPE,
    "ImplementationDataType": PackageRole.IMPLEMENTATION_DATA_TYPE,
    "MODE_DECLARATION": PackageRole.MODE_DECLARATION,
    "ModeDeclaration": PackageRole.MODE_DECLARATION,
    "PORT_INTERFACE": PackageRole.PORT_INTERFACE,
    "PortInterface": PackageRole.PORT_INTERFACE,
    "Unit": PackageRole.UNIT,
    "UNIT": PackageRole.UNIT,
    "CONSTANT": PackageRole.CONSTANT,
    "Constant": PackageRole.CONSTANT,
}


def str_to_package_role(name: str) -> PackageRole:
    """
    Convert string to PackageRole Enum
    """
    return _PACKAGE_ROLE_MAP[name]
