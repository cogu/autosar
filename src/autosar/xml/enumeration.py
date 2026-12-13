"""
Enum Definitions
"""

from enum import Enum, StrEnum

# from typing import Any
from dataclasses import dataclass
import autosar.base as ar_base
import autosar.xml.exception as ar_exception


class ApiPrinciple(Enum):
    """
    AR:API-PRINCIPLE-ENUM--SIMPLE
    """

    COMMON = 0
    PER_EXECUTABLE = 1


class ArgumentDirection(Enum):
    """
    AR:ARGUMENT-DIRECTION-ENUM--SIMPLE
    """

    IN = 0
    INOUT = 1
    OUT = 2


class ArrayImplPolicy(Enum):
    """
    AR:ARRAY-IMPL-POLICY-ENUM--SIMPLE
    """

    PAYLOAD_AS_ARRAY = 0
    PAYLOAD_AS_POINTER_TO_ARRAY = 1


class ArraySizeHandling(Enum):
    """
    AR:ARRAY-SIZE-HANDLING-ENUM--SIMPLE
    """

    ALL_INDICES_DIFFERENT_ARRAY_SIZE = 0
    ALL_INDICES_SAME_ARRAY_SIZE = 1
    INHERITED_FROM_ARRAY_ELEMENT_TYPE_SIZE = 2


class ArraySizeSemantics(Enum):
    """
    AR:ARRAY-SIZE-SEMANTICS-ENUM--SIMPLE
    """

    FIXED_SIZE = 0
    VARIABLE_SIZE = 1


class BaseTypeEncoding(StrEnum):
    """
    AR:BASE-TYPE-ENCODING-STRING--SIMPLE

    Standardized SwBaseType value encodings per [TPS_SWCT_01845].
    Subclasses StrEnum so members are strings and interoperate directly
    with raw/custom encoding strings.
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


class ByteOrder(Enum):
    """
    BYTE-ORDER-ENUM
    Note: The XML schema uses phrasing such as
    "most significant byte first" but we will
    instead use the most recognized terminology
    amongst software developers.
    """

    BIG_ENDIAN = 0
    LITTLE_ENDIAN = 1
    OPAQUE = 2


class CalibrationAxisCategory(Enum):
    """
    AR:CALPRM-AXIS-CATEGORY-ENUM--SIMPLE

    Note: Values match schema atp.EnumerationLiteralIndex.
    Removed/obsolete entries in schema:
      - COM-AXIS (1)
      - CURVE_AXIS (2)
      - CURVE-AXIS (3)
      - FIX-AXIS (5)
      - RES-AXIS (7)
      - STD-AXIS (9)
    """

    COM_AXIS = 0
    FIX_AXIS = 4
    RES_AXIS = 6
    STD_AXIS = 8


class CallPoint(Enum):
    """
    Used internally to differentiate between
    call point types
    """

    ASYNC = 0
    SYNC = 1


class CompuScaleContent(Enum):
    """
    Used internally to differentiate the
    content type of CompuScale elements
    """

    NONE = 0      # No content
    CONSTANT = 1  # Content is AR:COMPU-SCALE-CONSTANT-CONTENTS
    RATIONAL = 2  # Content is COMPU-SCALE-RATIONAL-FORMULA


class DataFilterType(Enum):
    """
    DATA-FILTER-TYPE-ENUM--SIMPLE
    """

    ALWAYS = 0
    MASKED_NEW_DIFFERS_MASKED_OLD = 1
    MASKED_NEW_DIFFERS_X = 2
    MASKED_NEW_EQUALS_X = 3
    NEVER = 4
    NEW_IS_OUTSIDE = 5
    NEW_IS_WITHIN = 6
    ONE_EVERY_N = 7


class DataTransformationErrorHandling(Enum):
    """
    DATA-TRANSFORMATION-ERROR-HANDLING-ENUM--SIMPLE
    """

    NO_TRANSFORMER_ERROR_HANDLING = 0
    TRANSFORMER_ERROR_HANDLING = 1


class DataTransformationStatusForwarding(Enum):
    """
    DATA-TRANSFORMATION-STATUS-FORWARDING-ENUM--SIMPLE
    """

    NO_TRANSFORMER_STATUS_FORWARDING = 0
    TRANSFORMER_STATUS_FORWARDING = 1


class DiagnosticAudience(Enum):
    """
    DIAGNOSTIC-AUDIENCE-ENUM--SIMPLE
    """

    AFTERMARKET = 0
    AFTER_SALES = 1
    DEVELOPMENT = 2
    MANUFACTURING = 3
    SUPPLIER = 4


class DiagnosticClearDtcNotification(Enum):
    """
    DIAGNOSTIC-CLEAR-DTC-NOTIFICATION-ENUM--SIMPLE
    """

    START = 0
    FINISH = 1


class DiagnosticDenominatorCondition(Enum):
    """
    DIAGNOSTIC-DENOMINATOR-CONDITION-ENUM--SIMPLE
    """

    COLDSTART = 0
    EVAP = 1
    CONDITION_500_MILES = 2
    INDIVIDUAL = 3
    OBD = 4
    CSERS = 5


class DiagnosticIndicatorType(Enum):
    """
    DIAGNOSTIC-INDICATOR-TYPE-ENUM--SIMPLE
    """

    AMBER_WARNING = 0
    MALFUNCTION = 1
    PROTECT_LAMP = 2
    RED_STOP_LAMP = 3
    WARNING = 4


class DiagnosticProcessingStyle(Enum):
    """
    DIAGNOSTIC-PROCESSING-STYLE-ENUM--SIMPLE
    """

    PROCESSING_STYLE_ASYNCHRONOUS = 0
    PROCESSING_STYLE_ASYNCHRONOUS_WITH_ERROR = 1
    PROCESSING_STYLE_SYNCHRONOUS = 2


class DiagnosticRoutineType(Enum):
    """
    DIAGNOSTIC-ROUTINE-TYPE-ENUM--SIMPLE
    """

    ASYNCHRONOUS = 0
    SYNCHRONOUS = 1


class DiagnosticServiceRequestCallbackType(Enum):
    """
    DIAGNOSTIC-SERVICE-REQUEST-CALLBACK-TYPE-ENUM--SIMPLE
    """

    REQUEST_CALLBACK_TYPE_MANUFACTURER = 0
    REQUEST_CALLBACK_TYPE_SUPPLIER = 1


class DiagnosticValueAccess(Enum):
    """
    DIAGNOSTIC-VALUE-ACCESS-ENUM--SIMPLE
    """

    READ_ONLY = 0
    READ_WRITE = 1
    WRITE_ONLY = 2


class DtcKind(Enum):
    """
    AR:DTC-KIND-ENUM--SIMPLE
    """

    EMISSION_RELATED_DTC = 0
    NON_EMMISSION_RELATED_DTC = 1


class DisplayPresentation(Enum):
    """DISPLAY-PRESENTATION-ENUM"""

    CONTINUOUS = 0
    DISCRETE = 1


class EmphasisFont(Enum):
    """
    E-ENUM-FONT--SIMPLE
    """

    DEFAULT = 0
    MONO = 1


class EmphasisType(Enum):
    """
    E-ENUM--SIMPLE
    """

    BOLD = 0
    BOLDITALIC = 1
    ITALIC = 2
    PLAIN = 3


class EventAcceptanceStatus(Enum):
    """
    EVENT-ACCEPTANCE-STATUS-ENUM--SIMPLE
    """

    EVENT_ACCEPTANCE_DISABLED = 0
    EVENT_ACCEPTANCE_ENABLED = 1


class Float(Enum):
    """
    FLOAT-ENUM--SIMPLE
    """

    FLOAT = 0
    NO_FLOAT = 1


class HandleInvalid(Enum):
    """
    HANDLE-INVALID-ENUM--SIMPLE
    """

    DONT_INVALIDATE = 0
    EXTERNAL_REPLACEMENT = 1
    KEEP = 2
    REPLACE = 3


class HandleOutOfRange(Enum):
    """
    HANDLE-OUT-OF-RANGE-ENUM--SIMPLE
    """

    DEFAULT = 0
    EXTERNAL_REPLACEMENT = 1
    IGNORE = 2
    INVALID = 3
    NONE = 4
    SATURATE = 5


class HandleOutOfRangeStatus(Enum):
    """
    HANDLE-OUT-OF-RANGE-STATUS-ENUM--SIMPLE
    """

    INDICATE = 0
    SILENT = 1


class HandleTerminationAndRestart(Enum):
    """
    HANDLE-TERMINATION-AND-RESTART-ENUM--SIMPLE
    """

    CAN_BE_TERMINATED = 0
    CAN_BE_TERMINATED_AND_RESTARTED = 1
    NO_SUPPORT = 2


class HandleTimeout(Enum):
    """
    HANDLE-TIMEOUT-ENUM--SIMPLE
    """

    NONE = 0
    REPLACE = 1
    REPLACE_BY_TIMEOUT_SUBSTITUTION_VALUE = 2


class IdentifiableSubTypes(Enum):
    """
    IDENTIFIABLE--SUBTYPES-ENUM

    This is just a small subset.
    More items will be added as implementation progresses.
    """

    ABSTRACT_IMPLEMENTATION_DATA_TYPE = 0
    ABSTRACT_IMPLEMENTATION_DATA_TYPE_ELEMENT = 1
    ABSTRACT_PROVIDED_PORT_PROTOTYPE = 2
    ABSTRACT_REQUIRED_PORT_PROTOTYPE = 3
    APPLICATION_ARRAY_DATA_TYPE = 4
    APPLICATION_ARRAY_ELEMENT = 5
    APPLICATION_COMPOSITE_DATA_TYPE = 6
    APPLICATION_COMPOSITE_ELEMENT_DATA_PROTOTYPE = 7
    APPLICATION_DATA_TYPE = 8
    APPLICATION_DEFERRED_DATA_TYPE = 9
    APPLICATION_ERROR = 10
    APPLICATION_PRIMITIVE_DATA_TYPE = 11
    APPLICATION_RECORD_DATA_TYPE = 12
    APPLICATION_RECORD_ELEMENT = 13
    APPLICATION_SW_COMPONENT_TYPE = 14
    AR_PACKAGE = 15
    ARGUMENT_DATA_PROTOTYPE = 16
    ASYNCHRONOUS_SERVER_CALL_POINT = 17
    ASYNCHRONOUS_SERVER_CALL_RESULT_POINT = 18
    ASYNCHRONOUS_SERVER_CALL_RETURNS_EVENT = 19
    AUTOSAR_DATA_PROTOTYPE = 20
    AUTOSAR_DATA_TYPE = 21
    BACKGROUND_EVENT = 22
    BSW_MODULE_ENTRY = 23
    CLIENT_SERVER_INTERFACE = 24
    CLIENT_SERVER_OPERATION = 25
    COMPLEX_DEVICE_DRIVER_SW_COMPONENT_TYPE = 26
    COMPOSITION_SW_COMPONENT_TYPE = 27
    COMPU_METHOD = 28
    CONSTANT_SPECIFICATION = 29
    CONSTANT_SPECIFICATION_MAPPING_SET = 30
    DATA_CONSTR = 31
    DATA_PROTOTYPE = 32
    DATA_RECEIVE_ERROR_EVENT = 33
    DATA_RECEIVED_EVENT = 34
    DATA_SEND_COMPLETED_EVENT = 35
    DATA_TYPE_MAPPING_SET = 36
    DATA_WRITE_COMPLETED_EVENT = 37
    DIAGNOSTIC_EVENT_NEEDS = 38
    DIAGNOSTIC_VALUE_NEEDS = 39
    ECU_ABSTRACTION_SW_COMPONENT_TYPE = 40
    E2E_PROFILE_COMPATIBILITY_PROPS = 41
    EXCLUSIVE_AREA = 42
    EXCLUSIVE_AREA_NESTING_ORDER = 43
    EXTERNAL_TRIGGER_OCCURRED_EVENT = 44
    FUNCTION_INHIBITION_NEEDS = 45
    IMPLEMENTATION_DATA_TYPE = 46
    IMPLEMENTATION_DATA_TYPE_ELEMENT = 47
    INIT_EVENT = 48
    INTERNAL_TRIGGER_OCCURRED_EVENT = 49
    INTERNAL_TRIGGERING_POINT = 50
    MODE_DECLARATION = 51
    MODE_DECLARATION_GROUP = 52
    MODE_DECLARATION_GROUP_PROTOTYPE = 53
    MODE_SWITCH_INTERFACE = 54
    MODE_SWITCH_POINT = 55
    MODE_SWITCHED_ACK_EVENT = 56
    NV_BLOCK_SW_COMPONENT_TYPE = 57
    NV_DATA_INTERFACE = 58
    OPERATION_INVOKED_EVENT = 59
    OS_TASK_EXECUTION_EVENT = 60
    P_PORT_PROTOTYPE = 61
    PARAMETER_DATA_PROTOTYPE = 62
    PARAMETER_INTERFACE = 63
    PER_INSTANCE_MEMORY = 64
    PHYSICAL_DIMENSION = 65
    PORT_GROUP = 66
    PORT_PROTOTYPE = 67
    PR_PORT_PROTOTYPE = 68
    R_PORT_PROTOTYPE = 69
    RUNNABLE_ENTITY = 70
    SENDER_RECEIVER_INTERFACE = 71
    SENSOR_ACTUATOR_SW_COMPONENT_TYPE = 72
    SERVICE_PROXY_SW_COMPONENT_TYPE = 73
    SERVICE_SW_COMPONENT_TYPE = 74
    SUPERVISED_ENTITY_CHECKPOINT_NEEDS = 75
    SW_ADDR_METHOD = 76
    SW_BASE_TYPE = 77
    SW_COMPONENT_PROTOTYPE = 78
    SWC_IMPLEMENTATION = 79
    SWC_INTERNAL_BEHAVIOR = 80
    SWC_MODE_MANAGER_ERROR_EVENT = 81
    SWC_MODE_SWITCH_EVENT = 82
    TIMING_EVENT = 83
    TRANSFORMER_HARD_ERROR_EVENT = 84
    TRIGGER = 85
    TRIGGER_INTERFACE = 86
    UNIT = 87
    VARIABLE_ACCESS = 88
    VARIABLE_DATA_PROTOTYPE = 89


class IntervalType(Enum):
    """
    INTERVAL-TYPE-ENUM--SIMPLE

    Don't include INFINITE as it's been marked obsolete.
    """

    CLOSED = 0
    OPEN = 1


class KeepWithPrevious(Enum):
    """
    AR:KEEP-WITH-PREVIOUS-ENUM--SIMPLE
    """

    KEEP = 0
    NO_KEEP = 1


class Language(Enum):
    """
    AR:L-ENUM--SIMPLE
    """

    AA = 0  # Afar
    AB = 1  # Abkhazian
    AF = 2  # Afrikaans
    AM = 3  # Amharic
    AR = 4  # Arabic
    AS = 5  # Assamese
    AY = 6  # Aymara
    AZ = 7  # Azerbaijani
    BA = 8  # Bashkir
    BE = 9  # Byelorussian
    BG = 10  # Bulgarian
    BH = 11  # Bihari
    BI = 12  # Bislama
    BN = 13  # Bengali
    BO = 14  # Tibetian
    BR = 15  # Breton
    CA = 16  # Catalan
    CO = 17  # Corsican
    CS = 18  # Czech
    CY = 19  # Welsh
    DA = 20  # Danish
    DE = 21  # German
    DZ = 22  # Bhutani
    EL = 23  # Greek
    EN = 24  # English
    EO = 25  # Esperanto
    ES = 26  # Spanish
    ET = 27  # Estonian
    EU = 28  # Basque
    FA = 29  # Persian
    FI = 30  # Finnish
    FJ = 31  # Fiji
    FO = 32  # Faeroese
    FOR_ALL = 33  # All languages
    FR = 34  # French
    FY = 35  # Frisian
    GA = 36  # Irish
    GD = 37  # Scots Gaelic
    GL = 38  # Galician
    GN = 39  # Guarani
    GU = 40  # Gjarati
    HA = 41  # Hausa
    HI = 42  # Hindi
    HR = 43  # Croatian
    HU = 44  # Hungarian
    HY = 45  # Armenian
    IA = 46  # Interlingua
    IE = 47  # Interlingue
    IK = 48  # Inupiak
    IN = 49  # Indonesian
    IS = 50  # Icelandic
    IT = 51  # Italian
    IW = 52  # Hebrew
    JA = 53  # Japanese
    JI = 54  # Yiddish
    JW = 55  # Javanese
    KA = 56  # Georgian
    KK = 57  # Kazakh
    KL = 58  # Greenlandic
    KM = 59  # Cambodian
    KN = 60  # Kannada
    KO = 61  # Korean
    KS = 62  # Kashmiri
    KU = 63  # Kurdish
    KY = 64  # Kirghiz
    LA = 65  # Latin
    LN = 66  # Lingala
    LO = 67  # Laothian
    LT = 68  # Lithuanian
    LV = 69  # Lavian, Lettish
    MG = 70  # Malagasy
    MI = 71  # Maori
    MK = 72  # Macedonian
    ML = 73  # Malayalam
    MN = 74  # Mongolian
    MO = 75  # Moldavian
    MR = 76  # Marathi
    MS = 77  # Malay
    MT = 78  # Maltese
    MY = 79  # Burmese
    NA = 80  # Nauru
    NE = 81  # Nepali
    NL = 82  # Dutch
    NO = 83  # Norwegian
    OC = 84  # Occitan
    OM = 85  # (Afan) Oromo
    OR = 86  # Oriya
    PA = 87  # Punjabi
    PL = 88  # Polish
    PS = 89  # Pashto, Pushto
    PT = 90  # Portuguese
    QU = 91  # Quechua
    RM = 92  # Rhaeto-Romance
    RN = 93  # Kirundi
    RO = 94  # Romanian
    RU = 95  # Russian
    RW = 96  # Kinyarwanda
    SA = 97  # Sanskrit
    SD = 98  # Sindhi
    SG = 99  # Sangro
    SH = 100  # Serbo-Croatian
    SI = 101  # Singhalese
    SK = 102  # Slovak
    SL = 103  # Slovenian
    SM = 104  # Samoan
    SN = 105  # Shona
    SO = 106  # Somali
    SQ = 107  # Albanian
    SR = 108  # Serbian
    SS = 109  # Siswati
    ST = 110  # Sesotho
    SU = 111  # Sundanese
    SV = 112  # Swedish
    SW = 113  # Swahili
    TA = 114  # Tamil
    TE = 115  # Tegulu
    TG = 116  # Tajik
    TH = 117  # Thai
    TI = 118  # Tigrinya
    TK = 119  # Turkmen
    TL = 120  # Tagalog
    TN = 121  # Setswana
    TO = 122  # Tonga
    TR = 123  # Turkish
    TS = 124  # Tsonga
    TT = 125  # Tatar
    TW = 126  # Twi
    UK = 127  # Ukrainian
    UR = 128  # Urdu
    UZ = 129  # Uzbek
    VI = 130  # Vietnamese
    VO = 131  # Volapuk
    WO = 132  # Wolof
    XH = 133  # Xhosa
    YO = 134  # Yoruba
    ZH = 135  # Chinese
    ZU = 136  # Zulu


class MaxCommMode(Enum):
    """
    MAX-COMM-MODE-ENUM--SIMPLE
    """

    FULL = 0
    NONE = 1
    SILENT = 2


class ModeAccess(Enum):
    """
    Used internally for selecting mode access
    """

    ACCESS = 0
    SWITCH = 1


class ModeActivationKind(Enum):
    """
    AR:MODE-ACTIVATION-KIND--SIMPLE
    """

    ON_ENTRY = 0
    ON_EXIT = 1
    ON_TRANSITION = 2


class ModeErrorReactionPolicy(Enum):
    """
    AR:MODE-ERROR-REACTION-POLICY-ENUM--SIMPLE
    """

    DEFAULT_MODE = 0
    LAST_MODE = 1


class Monotony(Enum):
    """
    AR:MONOTONY-ENUM--SIMPLE"
    """

    DECREASING = 0
    INCREASING = 1
    MONOTONOUS = 2
    NO_MONOTONY = 3
    STRICTLY_DECREASING = 4
    STRICTLY_INCREASING = 5
    STRICT_MONOTONOUS = 6


class NvBlockNeedsReliability(Enum):
    """
    AR:NV-BLOCK-NEEDS-RELIABILITY-ENUM--SIMPLE
    """

    ERROR_CORRECTION = 0
    ERROR_DETECTION = 1
    NO_PROTECTION = 2


class NvBlockNeedsWritingPriority(Enum):
    """
    AR:NV-BLOCK-NEEDS-WRITING-PRIORITY-ENUM--SIMPLE
    """

    HIGH = 0
    LOW = 1
    MEDIUM = 2


class OperationCycleType(Enum):
    """
    OPERATION-CYCLE-TYPE-ENUM--SIMPLE
    """

    IGNITION = 0
    OBD_DCY = 1
    OTHER = 2
    POWER = 3
    TIME = 4
    WARMUP = 5


class ObdRatioConnectionKind(Enum):
    """
    OBD-RATIO-CONNECTION-KIND-ENUM--SIMPLE
    """

    API_USE = 0
    OBSERVER = 1


class PackageRole(Enum):
    """
    Supported package roles
    """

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


class PageBreak(Enum):
    """
    AR:CHAPTER-ENUM-BREAK--SIMPLE
    """

    BREAK = 0
    NO_BREAK = 1


class PageWide(Enum):
    """
    AR:PGWIDE-ENUM--SIMPLE
    """

    NO_PGWIDE = 0
    PGWIDE = 1


class PortAccess(Enum):
    """
    Used internally for selecting port access type
    """

    EXPLICIT = 0
    IMPLICIT = 1


class ReadResult(Enum):
    """
    Used internally for selecting how the result is
    passed for explcit read.
    """

    BY_ARGUMENT = 0
    BY_VALUE = 1


class RamBlockStatusControl(Enum):
    """
    AR:RAM-BLOCK-STATUS-CONTROL-ENUM--SIMPLE
    """

    API = 0
    NV_RAM_MANAGER = 1


class ReentrancyLevel(Enum):
    """
    AR:REENTRANCY-LEVEL-ENUM--SIMPLE
    """

    MULTICORE_REENTRANT = 0
    NON_REENTRANT = 1
    SINGLE_CORE_REENTRANT = 2


class ReportBehavior(Enum):
    """
    AR:REPORT-BEHAVIOR-ENUM--SIMPLE
    """

    REPORT_AFTER_INIT = 0
    REPORT_BEFORE_INIT = 1


class RteApiReturnValueProvision(Enum):
    """
    AR:RTE-API-RETURN-VALUE-PROVISION-ENUM--SIMPLE
    """

    RETURN_VALUE_PROVIDED = 0
    NO_RETURN_VALUE_PROVIDED = 1


class ScaleConstraintValidity(Enum):
    """
    AR:SCALE-CONSTR-VALIDITY-ENUM--SIMPLE
    """

    NOT_AVAILABLE = 0
    NOT_DEFINED = 1
    NOT_VALID = 2
    VALID = 3


class ServerArgImplPolicy(Enum):
    """
    AR:SERVER-ARGUMENT-IMPL-POLICY-ENUM--SIMPLE
    """

    USE_ARGUMENT_TYPE = 0
    # USE_ARRAY_BASED_TYPE --- REMOVED
    USE_VOID = 2


class ServiceDiagnosticRelevance(Enum):
    """
    AR:SERVICE-DIAGNOSTIC-RELEVANCE-ENUM--SIMPLE
    """

    IS_NOT_RELEVANT = 0
    IS_RELEVANT = 1


class ServiceKind(Enum):
    """
    SERVICE-PROVIDER-ENUM--SIMPLE
    """

    ANY_STANDARDIZED = 0
    BASIC_SOFTWARE_MODE_MANAGER = 1
    COM_MANAGER = 2
    CRYPTO_KEY_MANAGEMENT = 23
    CRYPTO_SERVICE_MANAGER = 3
    DEFAULT_ERROR_TRACER = 4
    DEVELOPMENT_ERROR_TRACER = 5
    DIAGNOSTIC_COMMUNICATION_MANAGER = 6
    DIAGNOSTIC_EVENT_MANAGER = 7
    DIAGNOSTIC_LOG_AND_TRACE = 8
    ECU_MANAGER = 9
    ERROR_TRACER = 18
    FUNCTION_INHIBITION_MANAGER = 10
    HARDWARE_TEST_MANAGER = 19
    INTRUSION_DETECTION_SECURITY_MANAGEMENT = 24
    J1939_DCM = 22
    J1939_REQUEST_MANAGER = 11
    NON_VOLATILE_RAM_MANAGER = 12
    OPERATING_SYSTEM = 13
    SECURE_ON_BOARD_COMMUNICATION = 14
    SYNC_BASE_TIME_MANAGER = 15
    V2X_FACILITIES = 20
    V2X_MANAGEMENT = 21
    VENDOR_SPECIFIC = 16
    WATCH_DOG_MANAGER = 17


class StorageConditionStatus(Enum):
    """
    STORAGE-CONDITION-STATUS-ENUM--SIMPLE
    """

    EVENT_STORAGE_DISABLED = 0
    EVENT_STORAGE_ENABLED = 1


class SupportBufferLocking(Enum):
    """
    SUPPORT-BUFFER-LOCKING-ENUM--SIMPLE
    """

    DOES_NOT_SUPPORT_BUFFER_LOCKING = 0
    SUPPORTS_BUFFER_LOCKING = 1


class SwCalibrationAccess(Enum):
    """
    AR:SW-CALIBRATION-ACCESS-ENUM--SIMPLE
    """

    NOT_ACCESSIBLE = 0
    READ_ONLY = 1
    READ_WRITE = 2


class SwImplPolicy(Enum):
    """
    AR:SW-IMPL-POLICY-ENUM
    """

    CONST = 0
    FIXED = 1
    MEASUREMENT_POINT = 2
    QUEUED = 3
    STANDARD = 4


class TransmissionMode(Enum):
    """
    AR:TRANSMISSION-MODE-DEFINITION-ENUM--SIMPLE
    """

    CYCLIC = 0
    CYCLIC_AND_ON_CHANGE = 1
    TRIGGERED = 2


class TriggerPoint(Enum):
    """
    Used internally to differentiate between trigger points
    """

    EXTERNAL = 0
    INTERNAL = 1


class ValueFormat(Enum):
    """
    Specifies the value format to use
    when writing XML (for the associated
    value).
    """

    DEFAULT = 0  # Let Python decide the format
    DECIMAL = 1
    HEXADECIMAL = 2
    BINARY = 3
    SCIENTIFIC = 4


class VariableAccessScope(Enum):
    """
    VARIABLE-ACCESS-SCOPE-ENUM--SIMPLE
    """

    COMMUNICATION_INTER_ECU = 0
    COMMUNICATION_INTRA_PARTITION = 1
    INTER_PARTITION_INTRA_ECU = 2


class VerificationStatusIndicationMode(Enum):
    """
    AR:VERIFICATION-STATUS-INDICATION-MODE-ENUM--SIMPLE
    """

    FAILURE_AND_SUCCESS = 0
    FAILURE_ONLY = 1


########################################


@dataclass
class VersionedEnumValue:
    """
    Versioned enumeration value
    """

    value: Enum
    valid_versions: set


@dataclass
class VersionedTextValue:
    """
    Versioned text value
    """

    value: str
    valid_versions: set


####
# Mapping between xml element and enumeratios
# Top level is the enumeration class
# Second level maps XML tags to instances
# of VersionedEnumValue.
# This keeps track of which enum values are valid in each AUTOSAR Schema version.
###

xml_to_enum_map: dict[str, dict] = {
    "ApiPrinciple": {
        "COMMON": ApiPrinciple.COMMON,
        "PER-EXECUTABLE": ApiPrinciple.PER_EXECUTABLE,
    },
    "ArgumentDirection": {
        "IN": ArgumentDirection.IN,
        "INOUT": ArgumentDirection.INOUT,
        "OUT": ArgumentDirection.OUT,
    },
    "ArrayImplPolicy": {
        "PAYLOAD-AS-ARRAY": VersionedEnumValue(ArrayImplPolicy.PAYLOAD_AS_ARRAY, {49, 50, 51}),
        "PAYLOAD-AS-POINTER-TO-ARRAY": VersionedEnumValue(ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY, {49, 50, 51}),
    },
    "ArraySizeHandling": {
        "ALL-INDICES-DIFFERENT-ARRAY-SIZE": ArraySizeHandling.ALL_INDICES_DIFFERENT_ARRAY_SIZE,
        "ALL-INDICES-SAME-ARRAY-SIZE": ArraySizeHandling.ALL_INDICES_SAME_ARRAY_SIZE,
        "INHERITED-FROM-ARRAY-ELEMENT-TYPE-SIZE": ArraySizeHandling.INHERITED_FROM_ARRAY_ELEMENT_TYPE_SIZE
    },
    "ArraySizeSemantics": {
        "FIXED-SIZE": ArraySizeSemantics.FIXED_SIZE,
        "VARIABLE-SIZE": ArraySizeSemantics.VARIABLE_SIZE
    },
    "ByteOrder": {
        "MOST-SIGNIFICANT-BYTE-FIRST": ByteOrder.BIG_ENDIAN,
        "MOST-SIGNIFICANT-BYTE-LAST": ByteOrder.LITTLE_ENDIAN,
        "OPAQUE": ByteOrder.OPAQUE,
    },
    "CalibrationAxisCategory": {
        "COM_AXIS": CalibrationAxisCategory.COM_AXIS,
        "COM-AXIS": CalibrationAxisCategory.COM_AXIS,
        "FIX_AXIS": CalibrationAxisCategory.FIX_AXIS,
        "FIX-AXIS": CalibrationAxisCategory.FIX_AXIS,
        "RES_AXIS": CalibrationAxisCategory.RES_AXIS,
        "RES-AXIS": CalibrationAxisCategory.RES_AXIS,
        "STD_AXIS": CalibrationAxisCategory.STD_AXIS,
        "STD-AXIS": CalibrationAxisCategory.STD_AXIS,
    },
    "DataFilterType": {
        "ALWAYS": DataFilterType.ALWAYS,
        "MASKED-NEW-DIFFERS-MASKED-OLD": DataFilterType.MASKED_NEW_DIFFERS_MASKED_OLD,
        "MASKED-NEW-DIFFERS-X": DataFilterType.MASKED_NEW_DIFFERS_X,
        "MASKED-NEW-EQUALS-X": DataFilterType.MASKED_NEW_EQUALS_X,
        "NEVER": DataFilterType.NEVER,
        "NEW-IS-OUTSIDE": DataFilterType.NEW_IS_OUTSIDE,
        "NEW-IS-WITHIN": DataFilterType.NEW_IS_WITHIN,
        "ONE-EVERY-N": DataFilterType.ONE_EVERY_N

    },
    "DataTransformationErrorHandling": {
        "NO-TRANSFORMER-ERROR-HANDLING": DataTransformationErrorHandling.NO_TRANSFORMER_ERROR_HANDLING,
        "TRANSFORMER-ERROR-HANDLING": DataTransformationErrorHandling.TRANSFORMER_ERROR_HANDLING
    },
    "DataTransformationStatusForwarding": {
        "NO-TRANSFORMER-STATUS-FORWARDING": DataTransformationStatusForwarding.NO_TRANSFORMER_STATUS_FORWARDING,
        "TRANSFORMER-STATUS-FORWARDING": DataTransformationStatusForwarding.TRANSFORMER_STATUS_FORWARDING
    },
    "DiagnosticAudience": {
        "AFTERMARKET": DiagnosticAudience.AFTERMARKET,
        "AFTER-SALES": DiagnosticAudience.AFTER_SALES,
        "DEVELOPMENT": DiagnosticAudience.DEVELOPMENT,
        "MANUFACTURING": DiagnosticAudience.MANUFACTURING,
        "SUPPLIER": DiagnosticAudience.SUPPLIER,
    },
    "DiagnosticClearDtcNotification": {
        "START": DiagnosticClearDtcNotification.START,
        "FINISH": DiagnosticClearDtcNotification.FINISH,
    },
    "DiagnosticDenominatorCondition": {
        "COLDSTART": DiagnosticDenominatorCondition.COLDSTART,
        "EVAP": DiagnosticDenominatorCondition.EVAP,
        "-500-MILES": DiagnosticDenominatorCondition.CONDITION_500_MILES,
        "500-MILES": DiagnosticDenominatorCondition.CONDITION_500_MILES,
        "INDIVIDUAL": DiagnosticDenominatorCondition.INDIVIDUAL,
        "OBD": DiagnosticDenominatorCondition.OBD,
        "CSERS": DiagnosticDenominatorCondition.CSERS,
    },
    "DiagnosticIndicatorType": {
        "AMBER-WARNING": DiagnosticIndicatorType.AMBER_WARNING,
        "MALFUNCTION": DiagnosticIndicatorType.MALFUNCTION,
        "PROTECT-LAMP": DiagnosticIndicatorType.PROTECT_LAMP,
        "RED-STOP-LAMP": DiagnosticIndicatorType.RED_STOP_LAMP,
        "WARNING": DiagnosticIndicatorType.WARNING,
    },
    "DiagnosticProcessingStyle": {
        "PROCESSING-STYLE-ASYNCHRONOUS": DiagnosticProcessingStyle.PROCESSING_STYLE_ASYNCHRONOUS,
        "PROCESSING-STYLE-ASYNCHRONOUS-WITH-ERROR": DiagnosticProcessingStyle.PROCESSING_STYLE_ASYNCHRONOUS_WITH_ERROR,
        "PROCESSING-STYLE-SYNCHRONOUS": DiagnosticProcessingStyle.PROCESSING_STYLE_SYNCHRONOUS,
    },
    "DiagnosticRoutineType": {
        "ASYNCHRONOUS": DiagnosticRoutineType.ASYNCHRONOUS,
        "SYNCHRONOUS": DiagnosticRoutineType.SYNCHRONOUS,
    },
    "DiagnosticServiceRequestCallbackType": {
        "REQUEST-CALLBACK-TYPE-MANUFACTURER": DiagnosticServiceRequestCallbackType.REQUEST_CALLBACK_TYPE_MANUFACTURER,
        "REQUEST-CALLBACK-TYPE-SUPPLIER": DiagnosticServiceRequestCallbackType.REQUEST_CALLBACK_TYPE_SUPPLIER,
    },
    "DiagnosticValueAccess": {
        "READ-ONLY": DiagnosticValueAccess.READ_ONLY,
        "READ-WRITE": DiagnosticValueAccess.READ_WRITE,
        "WRITE-ONLY": DiagnosticValueAccess.WRITE_ONLY,
    },
    "DtcKind": {
        "EMISSION-RELATED-DTC": DtcKind.EMISSION_RELATED_DTC,
        "NON-EMMISSION-RELATED-DTC": DtcKind.NON_EMMISSION_RELATED_DTC,
    },
    "DisplayPresentation": {
        "PRESENTATION-CONTINUOUS": DisplayPresentation.CONTINUOUS,
        "PRESENTATION-DISCRETE": DisplayPresentation.DISCRETE
    },
    "EmphasisFont": {
        "DEFAULT": EmphasisFont.DEFAULT,
        "MONO": EmphasisFont.MONO,
    },
    "EmphasisType": {
        "BOLD": EmphasisType.BOLD,
        "BOLDITALIC": EmphasisType.BOLDITALIC,
        "ITALIC": EmphasisType.ITALIC,
        "PLAIN": EmphasisType.PLAIN,
    },
    "EventAcceptanceStatus": {
        "EVENT-ACCEPTANCE-DISABLED": EventAcceptanceStatus.EVENT_ACCEPTANCE_DISABLED,
        "EVENT-ACCEPTANCE-ENABLED": EventAcceptanceStatus.EVENT_ACCEPTANCE_ENABLED,
    },
    "Float": {
        "FLOAT": Float.FLOAT,
        "NO-FLOAT": Float.NO_FLOAT,
    },
    "HandleInvalid": {
        "DONT-INVALIDATE": HandleInvalid.DONT_INVALIDATE,
        "EXTERNAL-REPLACEMENT": HandleInvalid.EXTERNAL_REPLACEMENT,
        "KEEP": HandleInvalid.KEEP,
        "REPLACE": HandleInvalid.REPLACE,
    },
    "HandleOutOfRange": {
        "DEFAULT": HandleOutOfRange.DEFAULT,
        "EXTERNAL-REPLACEMENT": HandleOutOfRange.EXTERNAL_REPLACEMENT,
        "IGNORE": HandleOutOfRange.IGNORE,
        "INVALID": HandleOutOfRange.INVALID,
        "NONE": HandleOutOfRange.NONE,
        "SATURATE": HandleOutOfRange.SATURATE
    },
    "HandleOutOfRangeStatus": {
        "INDICATE": HandleOutOfRangeStatus.INDICATE,
        "SILENT": HandleOutOfRangeStatus.SILENT,
    },
    "HandleTerminationAndRestart": {
        "CAN-BE-TERMINATED": HandleTerminationAndRestart.CAN_BE_TERMINATED,
        "CAN-BE-TERMINATED-AND-RESTARTED": HandleTerminationAndRestart.CAN_BE_TERMINATED_AND_RESTARTED,
        "NO-SUPPORT": HandleTerminationAndRestart.NO_SUPPORT,
    },
    "HandleTimeout": {
        "NONE": HandleTimeout.NONE,
        "REPLACE": HandleTimeout.REPLACE,
        "REPLACE-BY-TIMEOUT-SUBSTITUTION-VALUE": HandleTimeout.REPLACE_BY_TIMEOUT_SUBSTITUTION_VALUE,
    },
    "IdentifiableSubTypes": {
        "ABSTRACT-IMPLEMENTATION-DATA-TYPE": IdentifiableSubTypes.ABSTRACT_IMPLEMENTATION_DATA_TYPE,
        "ABSTRACT-IMPLEMENTATION-DATA-TYPE-ELEMENT": IdentifiableSubTypes.ABSTRACT_IMPLEMENTATION_DATA_TYPE_ELEMENT,
        "ABSTRACT-PROVIDED-PORT-PROTOTYPE": IdentifiableSubTypes.ABSTRACT_PROVIDED_PORT_PROTOTYPE,
        "ABSTRACT-REQUIRED-PORT-PROTOTYPE": IdentifiableSubTypes.ABSTRACT_REQUIRED_PORT_PROTOTYPE,
        "APPLICATION-ARRAY-DATA-TYPE": IdentifiableSubTypes.APPLICATION_ARRAY_DATA_TYPE,
        "APPLICATION-ARRAY-ELEMENT": IdentifiableSubTypes.APPLICATION_ARRAY_ELEMENT,
        "APPLICATION-COMPOSITE-DATA-TYPE": IdentifiableSubTypes.APPLICATION_COMPOSITE_DATA_TYPE,
        "APPLICATION-COMPOSITE-ELEMENT-DATA-PROTOTYPE": IdentifiableSubTypes.APPLICATION_COMPOSITE_ELEMENT_DATA_PROTOTYPE, # noqa E501 pylint: disable=C0301
        "APPLICATION-DATA-TYPE": IdentifiableSubTypes.APPLICATION_DATA_TYPE,
        "APPLICATION-DEFERRED-DATA-TYPE": IdentifiableSubTypes.APPLICATION_DEFERRED_DATA_TYPE,
        "APPLICATION-ERROR": IdentifiableSubTypes.APPLICATION_ERROR,
        "APPLICATION-PRIMITIVE-DATA-TYPE": IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE,
        "APPLICATION-RECORD-DATA-TYPE": IdentifiableSubTypes.APPLICATION_RECORD_DATA_TYPE,
        "APPLICATION-RECORD-ELEMENT": IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT,
        "APPLICATION-SW-COMPONENT-TYPE": IdentifiableSubTypes.APPLICATION_SW_COMPONENT_TYPE,
        "AR-PACKAGE": IdentifiableSubTypes.AR_PACKAGE,
        "ARGUMENT-DATA-PROTOTYPE": IdentifiableSubTypes.ARGUMENT_DATA_PROTOTYPE,
        "ASYNCHRONOUS-SERVER-CALL-POINT": IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_POINT,
        "ASYNCHRONOUS-SERVER-CALL-RESULT-POINT": IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_RESULT_POINT,
        "ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT": IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_RETURNS_EVENT,
        "AUTOSAR-DATA-PROTOTYPE": IdentifiableSubTypes.AUTOSAR_DATA_PROTOTYPE,
        "AUTOSAR-DATA-TYPE": IdentifiableSubTypes.AUTOSAR_DATA_TYPE,
        "BACKGROUND-EVENT": IdentifiableSubTypes.BACKGROUND_EVENT,
        "BSW-MODULE-ENTRY": IdentifiableSubTypes.BSW_MODULE_ENTRY,
        "CLIENT-SERVER-INTERFACE": IdentifiableSubTypes.CLIENT_SERVER_INTERFACE,
        "CLIENT-SERVER-OPERATION": IdentifiableSubTypes.CLIENT_SERVER_OPERATION,
        "COMPLEX-DEVICE-DRIVER-SW-COMPONENT-TYPE": IdentifiableSubTypes.COMPLEX_DEVICE_DRIVER_SW_COMPONENT_TYPE,
        "COMPOSITION-SW-COMPONENT-TYPE": IdentifiableSubTypes.COMPOSITION_SW_COMPONENT_TYPE,
        "COMPU-METHOD": IdentifiableSubTypes.COMPU_METHOD,
        "CONSTANT-SPECIFICATION": IdentifiableSubTypes.CONSTANT_SPECIFICATION,
        "CONSTANT-SPECIFICATION-MAPPING-SET": IdentifiableSubTypes.CONSTANT_SPECIFICATION_MAPPING_SET,
        "DATA-CONSTR": IdentifiableSubTypes.DATA_CONSTR,
        "DATA-PROTOTYPE": IdentifiableSubTypes.DATA_PROTOTYPE,
        "DATA-RECEIVE-ERROR-EVENT": IdentifiableSubTypes.DATA_RECEIVE_ERROR_EVENT,
        "DATA-RECEIVED-EVENT": IdentifiableSubTypes.DATA_RECEIVED_EVENT,
        "DATA-SEND-COMPLETED-EVENT": IdentifiableSubTypes.DATA_SEND_COMPLETED_EVENT,
        "DATA-TYPE-MAPPING-SET": IdentifiableSubTypes.DATA_TYPE_MAPPING_SET,
        "DATA-WRITE-COMPLETED-EVENT": IdentifiableSubTypes.DATA_WRITE_COMPLETED_EVENT,
        "DIAGNOSTIC-EVENT-NEEDS": IdentifiableSubTypes.DIAGNOSTIC_EVENT_NEEDS,
        "DIAGNOSTIC-VALUE-NEEDS": IdentifiableSubTypes.DIAGNOSTIC_VALUE_NEEDS,
        "ECU-ABSTRACTION-SW-COMPONENT-TYPE": IdentifiableSubTypes.ECU_ABSTRACTION_SW_COMPONENT_TYPE,
        "E-2-E-PROFILE-COMPATIBILITY-PROPS": IdentifiableSubTypes.E2E_PROFILE_COMPATIBILITY_PROPS,
        "EXCLUSIVE-AREA": IdentifiableSubTypes.EXCLUSIVE_AREA,
        "EXCLUSIVE-AREA-NESTING-ORDER": IdentifiableSubTypes.EXCLUSIVE_AREA_NESTING_ORDER,
        "EXTERNAL-TRIGGER-OCCURRED-EVENT": IdentifiableSubTypes.EXTERNAL_TRIGGER_OCCURRED_EVENT,
        "FUNCTION-INHIBITION-NEEDS": IdentifiableSubTypes.FUNCTION_INHIBITION_NEEDS,
        "IMPLEMENTATION-DATA-TYPE": IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE,
        "IMPLEMENTATION-DATA-TYPE-ELEMENT": IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE_ELEMENT,
        "INIT-EVENT": IdentifiableSubTypes.INIT_EVENT,
        "INTERNAL-TRIGGER-OCCURRED-EVENT": IdentifiableSubTypes.INTERNAL_TRIGGER_OCCURRED_EVENT,
        "INTERNAL-TRIGGERING-POINT": IdentifiableSubTypes.INTERNAL_TRIGGERING_POINT,
        "MODE-DECLARATION": IdentifiableSubTypes.MODE_DECLARATION,
        "MODE-DECLARATION-GROUP": IdentifiableSubTypes.MODE_DECLARATION_GROUP,
        "MODE-DECLARATION-GROUP-PROTOTYPE": IdentifiableSubTypes.MODE_DECLARATION_GROUP_PROTOTYPE,
        "MODE-SWITCH-INTERFACE": IdentifiableSubTypes.MODE_SWITCH_INTERFACE,
        "MODE-SWITCH-POINT": IdentifiableSubTypes.MODE_SWITCH_POINT,
        "MODE-SWITCHED-ACK-EVENT": IdentifiableSubTypes.MODE_SWITCHED_ACK_EVENT,
        "NV-BLOCK-SW-COMPONENT-TYPE": IdentifiableSubTypes.NV_BLOCK_SW_COMPONENT_TYPE,
        "NV-DATA-INTERFACE": IdentifiableSubTypes.NV_DATA_INTERFACE,
        "OPERATION-INVOKED-EVENT": IdentifiableSubTypes.OPERATION_INVOKED_EVENT,
        "OS-TASK-EXECUTION-EVENT": IdentifiableSubTypes.OS_TASK_EXECUTION_EVENT,
        "P-PORT-PROTOTYPE": IdentifiableSubTypes.P_PORT_PROTOTYPE,
        "PARAMETER-DATA-PROTOTYPE": IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE,
        "PARAMETER-INTERFACE": IdentifiableSubTypes.PARAMETER_INTERFACE,
        "PER-INSTANCE-MEMORY": IdentifiableSubTypes.PER_INSTANCE_MEMORY,
        "PHYSICAL-DIMENSION": IdentifiableSubTypes.PHYSICAL_DIMENSION,
        "PORT-GROUP": IdentifiableSubTypes.PORT_GROUP,
        "PORT-PROTOTYPE": IdentifiableSubTypes.PORT_PROTOTYPE,
        "PR-PORT-PROTOTYPE": IdentifiableSubTypes.PR_PORT_PROTOTYPE,
        "R-PORT-PROTOTYPE": IdentifiableSubTypes.R_PORT_PROTOTYPE,
        "RUNNABLE-ENTITY": IdentifiableSubTypes.RUNNABLE_ENTITY,
        "SENDER-RECEIVER-INTERFACE": IdentifiableSubTypes.SENDER_RECEIVER_INTERFACE,
        "SENSOR-ACTUATOR-SW-COMPONENT-TYPE": IdentifiableSubTypes.SENSOR_ACTUATOR_SW_COMPONENT_TYPE,
        "SERVICE-PROXY-SW-COMPONENT-TYPE": IdentifiableSubTypes.SERVICE_PROXY_SW_COMPONENT_TYPE,
        "SERVICE-SW-COMPONENT-TYPE": IdentifiableSubTypes.SERVICE_SW_COMPONENT_TYPE,
        "SUPERVISED-ENTITY-CHECKPOINT-NEEDS": IdentifiableSubTypes.SUPERVISED_ENTITY_CHECKPOINT_NEEDS,
        "SW-ADDR-METHOD": IdentifiableSubTypes.SW_ADDR_METHOD,
        "SW-BASE-TYPE": IdentifiableSubTypes.SW_BASE_TYPE,
        "SW-COMPONENT-PROTOTYPE": IdentifiableSubTypes.SW_COMPONENT_PROTOTYPE,
        "SWC-IMPLEMENTATION": IdentifiableSubTypes.SWC_IMPLEMENTATION,
        "SWC-INTERNAL-BEHAVIOR": IdentifiableSubTypes.SWC_INTERNAL_BEHAVIOR,
        "SWC-MODE-MANAGER-ERROR-EVENT": IdentifiableSubTypes.SWC_MODE_MANAGER_ERROR_EVENT,
        "SWC-MODE-SWITCH-EVENT": IdentifiableSubTypes.SWC_MODE_SWITCH_EVENT,
        "TIMING-EVENT": IdentifiableSubTypes.TIMING_EVENT,
        "TRANSFORMER-HARD-ERROR-EVENT": IdentifiableSubTypes.TRANSFORMER_HARD_ERROR_EVENT,
        "TRIGGER": IdentifiableSubTypes.TRIGGER,
        "TRIGGER-INTERFACE": IdentifiableSubTypes.TRIGGER_INTERFACE,
        "UNIT": IdentifiableSubTypes.UNIT,
        "VARIABLE-ACCESS": IdentifiableSubTypes.VARIABLE_ACCESS,
        "VARIABLE-DATA-PROTOTYPE": IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE,
    },
    "IntervalType": {
        "CLOSED": IntervalType.CLOSED,
        "OPEN": IntervalType.OPEN
    },
    "KeepWithPrevious": {
        "KEEP": KeepWithPrevious.KEEP,
        "NO-KEEP": KeepWithPrevious.NO_KEEP,
    },
    "Language": {
        "AA": Language.AA,
        "AB": Language.AB,
        "AF": Language.AF,
        "AM": Language.AM,
        "AR": Language.AR,
        "AS": Language.AS,
        "AY": Language.AY,
        "AZ": Language.AZ,
        "BA": Language.BA,
        "BE": Language.BE,
        "BG": Language.BG,
        "BH": Language.BH,
        "BI": Language.BI,
        "BN": Language.BN,
        "BO": Language.BO,
        "BR": Language.BR,
        "CA": Language.CA,
        "CO": Language.CO,
        "CS": Language.CS,
        "CY": Language.CY,
        "DA": Language.DA,
        "DE": Language.DE,
        "DZ": Language.DZ,
        "EL": Language.EL,
        "EN": Language.EN,
        "EO": Language.EO,
        "ES": Language.ES,
        "ET": Language.ET,
        "EU": Language.EU,
        "FA": Language.FA,
        "FI": Language.FI,
        "FJ": Language.FJ,
        "FO": Language.FO,
        "FOR-ALL": Language.FOR_ALL,
        "FR": Language.FR,
        "FY": Language.FY,
        "GA": Language.GA,
        "GD": Language.GD,
        "GL": Language.GL,
        "GN": Language.GN,
        "GU": Language.GU,
        "HA": Language.HA,
        "HI": Language.HI,
        "HR": Language.HR,
        "HU": Language.HU,
        "HY": Language.HY,
        "IA": Language.IA,
        "IE": Language.IE,
        "IK": Language.IK,
        "IN": Language.IN,
        "IS": Language.IS,
        "IT": Language.IT,
        "IW": Language.IW,
        "JA": Language.JA,
        "JI": Language.JI,
        "JW": Language.JW,
        "KA": Language.KA,
        "KK": Language.KK,
        "KL": Language.KL,
        "KM": Language.KM,
        "KN": Language.KN,
        "KO": Language.KO,
        "KS": Language.KS,
        "KU": Language.KU,
        "KY": Language.KY,
        "LA": Language.LA,
        "LN": Language.LN,
        "LO": Language.LO,
        "LT": Language.LT,
        "LV": Language.LV,
        "MG": Language.MG,
        "MI": Language.MI,
        "MK": Language.MK,
        "ML": Language.ML,
        "MN": Language.MN,
        "MO": Language.MO,
        "MR": Language.MR,
        "MS": Language.MS,
        "MT": Language.MT,
        "MY": Language.MY,
        "NA": Language.NA,
        "NE": Language.NE,
        "NL": Language.NL,
        "NO": Language.NO,
        "OC": Language.OC,
        "OM": Language.OM,
        "OR": Language.OR,
        "PA": Language.PA,
        "PL": Language.PL,
        "PS": Language.PS,
        "PT": Language.PT,
        "QU": Language.QU,
        "RM": Language.RM,
        "RN": Language.RN,
        "RO": Language.RO,
        "RU": Language.RU,
        "RW": Language.RW,
        "SA": Language.SA,
        "SD": Language.SD,
        "SG": Language.SG,
        "SH": Language.SH,
        "SI": Language.SI,
        "SK": Language.SK,
        "SL": Language.SL,
        "SM": Language.SM,
        "SN": Language.SN,
        "SO": Language.SO,
        "SQ": Language.SQ,
        "SR": Language.SR,
        "SS": Language.SS,
        "ST": Language.ST,
        "SU": Language.SU,
        "SV": Language.SV,
        "SW": Language.SW,
        "TA": Language.TA,
        "TE": Language.TE,
        "TG": Language.TG,
        "TH": Language.TH,
        "TI": Language.TI,
        "TK": Language.TK,
        "TL": Language.TL,
        "TN": Language.TN,
        "TO": Language.TO,
        "TR": Language.TR,
        "TS": Language.TS,
        "TT": Language.TT,
        "TW": Language.TW,
        "UK": Language.UK,
        "UR": Language.UR,
        "UZ": Language.UZ,
        "VI": Language.VI,
        "VO": Language.VO,
        "WO": Language.WO,
        "XH": Language.XH,
        "YO": Language.YO,
        "ZH": Language.ZH,
        "ZU": Language.ZU,
    },
    "MaxCommMode": {
        "FULL": MaxCommMode.FULL,
        "NONE": MaxCommMode.NONE,
        "SILENT": MaxCommMode.SILENT,
    },
    "ModeActivationKind": {
        "ON-ENTRY": ModeActivationKind.ON_ENTRY,
        "ON-EXIT": ModeActivationKind.ON_EXIT,
        "ON-TRANSITION": ModeActivationKind.ON_TRANSITION,
    },
    "ModeErrorReactionPolicy": {
        "DEFAULT-MODE": ModeErrorReactionPolicy.DEFAULT_MODE,
        "LAST-MODE": ModeErrorReactionPolicy.LAST_MODE
    },
    "Monotony": {
        "DECREASING": Monotony.DECREASING,
        "INCREASING": Monotony.INCREASING,
        "MONOTONOUS": Monotony.MONOTONOUS,
        "NO-MONOTONY": Monotony.NO_MONOTONY,
        "STRICTLY-DECREASING": Monotony.STRICTLY_DECREASING,
        "STRICTLY-INCREASING": Monotony.STRICTLY_INCREASING,
        "STRICT-MONOTONOUS": Monotony.STRICT_MONOTONOUS,
    },
    "NvBlockNeedsReliability": {
        "ERROR-CORRECTION": NvBlockNeedsReliability.ERROR_CORRECTION,
        "ERROR-DETECTION": NvBlockNeedsReliability.ERROR_DETECTION,
        "NO-PROTECTION": NvBlockNeedsReliability.NO_PROTECTION,
    },
    "NvBlockNeedsWritingPriority": {
        "HIGH": NvBlockNeedsWritingPriority.HIGH,
        "LOW": NvBlockNeedsWritingPriority.LOW,
        "MEDIUM": NvBlockNeedsWritingPriority.MEDIUM,
    },
    "ObdRatioConnectionKind": {
        "API-USE": ObdRatioConnectionKind.API_USE,
        "OBSERVER": ObdRatioConnectionKind.OBSERVER,
    },
    "OperationCycleType": {
        "IGNITION": OperationCycleType.IGNITION,
        "OBD-DCY": OperationCycleType.OBD_DCY,
        "OTHER": OperationCycleType.OTHER,
        "POWER": OperationCycleType.POWER,
        "TIME": OperationCycleType.TIME,
        "WARMUP": OperationCycleType.WARMUP,
    },
    "PageBreak": {
        "BREAK": PageBreak.BREAK,
        "NO-BREAK": PageBreak.NO_BREAK,
    },
    "PageWide": {
        "NO-PGWIDE": PageWide.NO_PGWIDE,
        "PGWIDE": PageWide.PGWIDE,
    },
    "RamBlockStatusControl": {
        "API": RamBlockStatusControl.API,
        "NV-RAM-MANAGER": RamBlockStatusControl.NV_RAM_MANAGER,
    },
    "ReentrancyLevel": {
        "MULTICORE-REENTRANT": ReentrancyLevel.MULTICORE_REENTRANT,
        "NON-REENTRANT": ReentrancyLevel.NON_REENTRANT,
        "SINGLE-CORE-REENTRANT": ReentrancyLevel.SINGLE_CORE_REENTRANT
    },
    "ReportBehavior": {
        "REPORT-AFTER-INIT": ReportBehavior.REPORT_AFTER_INIT,
        "REPORT-BEFORE-INIT": ReportBehavior.REPORT_BEFORE_INIT,
    },
    "RteApiReturnValueProvision": {
        "RETURN-VALUE-PROVIDED": RteApiReturnValueProvision.RETURN_VALUE_PROVIDED,
        "NO-RETURN-VALUE-PROVIDED": RteApiReturnValueProvision.NO_RETURN_VALUE_PROVIDED
    },
    "ScaleConstraintValidity": {
        "NOT-AVAILABLE": ScaleConstraintValidity.NOT_AVAILABLE,
        "NOT-DEFINED": ScaleConstraintValidity.NOT_DEFINED,
        "NOT-VALID": ScaleConstraintValidity.NOT_VALID,
        "VALID": ScaleConstraintValidity.VALID
    },
    "ServerArgImplPolicy": {
        "USE-ARGUMENT-TYPE": ServerArgImplPolicy.USE_ARGUMENT_TYPE,
        "USE-VOID": ServerArgImplPolicy.USE_VOID
    },
    "ServiceDiagnosticRelevance": {
        "IS-NOT-RELEVANT": ServiceDiagnosticRelevance.IS_NOT_RELEVANT,
        "IS-RELEVANT": ServiceDiagnosticRelevance.IS_RELEVANT,
    },
    "StorageConditionStatus": {
        "EVENT-STORAGE-DISABLED": StorageConditionStatus.EVENT_STORAGE_DISABLED,
        "EVENT-STORAGE-ENABLED": StorageConditionStatus.EVENT_STORAGE_ENABLED,
    },
    "SupportBufferLocking": {
        "DOES-NOT-SUPPORT-BUFFER-LOCKING": SupportBufferLocking.DOES_NOT_SUPPORT_BUFFER_LOCKING,
        "SUPPORTS-BUFFER-LOCKING": SupportBufferLocking.SUPPORTS_BUFFER_LOCKING
    },
    "SwCalibrationAccess": {
        "NOT-ACCESSIBLE": SwCalibrationAccess.NOT_ACCESSIBLE,
        "READ-ONLY": SwCalibrationAccess.READ_ONLY,
        "READ-WRITE": SwCalibrationAccess.READ_WRITE,
    },
    "SwImplPolicy": {
        "CONST": SwImplPolicy.CONST,
        "FIXED": SwImplPolicy.FIXED,
        "MEASUREMENT-POINT": SwImplPolicy.MEASUREMENT_POINT,
        "QUEUED": SwImplPolicy.QUEUED,
        "STANDARD": SwImplPolicy.STANDARD
    },
    "TransmissionMode": {
        "CYCLIC": TransmissionMode.CYCLIC,
        "CYCLIC-AND-ON-CHANGE": TransmissionMode.CYCLIC_AND_ON_CHANGE,
        "TRIGGERED": TransmissionMode.TRIGGERED
    },
    "VariableAccessScope": {
        "COMMUNICATION-INTER-ECU": VariableAccessScope.COMMUNICATION_INTER_ECU,
        "COMMUNICATION-INTRA-PARTITION": VariableAccessScope.COMMUNICATION_INTRA_PARTITION,
        "INTER-PARTITION-INTRA-ECU": VariableAccessScope.INTER_PARTITION_INTRA_ECU,
    },
    "VerificationStatusIndicationMode": {
        "FAILURE-AND-SUCCESS": VerificationStatusIndicationMode.FAILURE_AND_SUCCESS,
        "FAILURE-ONLY": VerificationStatusIndicationMode.FAILURE_ONLY,
    }
}


def xml_to_enum(enum_type_name: str, xml_text: str, schema_version: int = ar_base.DEFAULT_SCHEMA_VERSION) -> Enum:
    """
    Converts XML string to Python-defined enumeration
    """
    enum_mapping: dict = xml_to_enum_map[enum_type_name]
    entry = enum_mapping[xml_text]
    if isinstance(entry, Enum):
        return entry
    elif isinstance(entry, VersionedEnumValue):
        if schema_version not in entry.valid_versions:
            raise ar_exception.VersionError(f"'{xml_text}'")
        return entry.value
    else:
        raise NotImplementedError(str(type(entry)))


# Mapping from enum back to XML string


enum_to_xml_map: dict[str, list] = {
    "ApiPrinciple": [
        "COMMON",          # 0
        "PER-EXECUTABLE",  # 1
    ],
    "ArgumentDirection": [
        "IN",  # 0
        "INOUT",  # 1
        "OUT",  # 2
    ],
    "ArrayImplPolicy": [
        VersionedTextValue("PAYLOAD-AS-ARRAY", {49, 50, 51}),             # 0
        VersionedTextValue("PAYLOAD-AS-POINTER-TO-ARRAY", {49, 50, 51}),  # 1
    ],
    "ArraySizeHandling": [
        "ALL-INDICES-DIFFERENT-ARRAY-SIZE",       # 0
        "ALL-INDICES-SAME-ARRAY-SIZE",            # 1
        "INHERITED-FROM-ARRAY-ELEMENT-TYPE-SIZE"  # 2
    ],
    "ArraySizeSemantics": [
        "FIXED-SIZE",     # 0
        "VARIABLE-SIZE",  # 1
    ],
    "ByteOrder": [
        "MOST-SIGNIFICANT-BYTE-FIRST",  # 0
        "MOST-SIGNIFICANT-BYTE-LAST",   # 1
        "OPAQUE",                       # 2
    ],
    "CalibrationAxisCategory": [
        "COM_AXIS",    # 0 (comAxis)
        "COM-AXIS",    # 1 (comAxis_O - removed)
        "CURVE_AXIS",  # 2 (curveAxis - removed)
        "CURVE-AXIS",  # 3 (curveAxis_O - removed)
        "FIX_AXIS",    # 4 (fixAXIS)
        "FIX-AXIS",    # 5 (fixAXIS_O - removed)
        "RES_AXIS",    # 6 (resAxis)
        "RES-AXIS",    # 7 (resAxis_O - removed)
        "STD_AXIS",    # 8 (stdAxis)
        "STD-AXIS",    # 9 (stdAxis_O - removed)
    ],
    "DataTransformationErrorHandling": [
        "NO-TRANSFORMER-ERROR-HANDLING",
        "TRANSFORMER-ERROR-HANDLING"
    ],
    "DataTransformationStatusForwarding": [
        "NO-TRANSFORMER-STATUS-FORWARDING",
        "TRANSFORMER-STATUS-FORWARDING"
    ],
    "DiagnosticAudience": [
        "AFTERMARKET",    # 0
        "AFTER-SALES",    # 1
        "DEVELOPMENT",    # 2
        "MANUFACTURING",  # 3
        "SUPPLIER",       # 4
    ],
    "DiagnosticClearDtcNotification": [
        "START",   # 0
        "FINISH",  # 1
    ],
    "DiagnosticDenominatorCondition": [
        "COLDSTART",   # 0
        "EVAP",        # 1
        "-500-MILES",  # 2
        "INDIVIDUAL",  # 3
        "OBD",         # 4
        "CSERS",       # 5
    ],
    "DiagnosticIndicatorType": [
        "AMBER-WARNING",  # 0
        "MALFUNCTION",    # 1
        "PROTECT-LAMP",   # 2
        "RED-STOP-LAMP",  # 3
        "WARNING",        # 4
    ],
    "DiagnosticProcessingStyle": [
        "PROCESSING-STYLE-ASYNCHRONOUS",             # 0
        "PROCESSING-STYLE-ASYNCHRONOUS-WITH-ERROR",  # 1
        "PROCESSING-STYLE-SYNCHRONOUS",              # 2
    ],
    "DiagnosticRoutineType": [
        "ASYNCHRONOUS",  # 0
        "SYNCHRONOUS",   # 1
    ],
    "DiagnosticServiceRequestCallbackType": [
        "REQUEST-CALLBACK-TYPE-MANUFACTURER",  # 0
        "REQUEST-CALLBACK-TYPE-SUPPLIER",      # 1
    ],
    "DiagnosticValueAccess": [
        "READ-ONLY",   # 0
        "READ-WRITE",  # 1
        "WRITE-ONLY",  # 2
    ],
    "DtcKind": [
        "EMISSION-RELATED-DTC",      # 0
        "NON-EMMISSION-RELATED-DTC",  # 1
    ],
    "DataFilterType": [
        "ALWAYS",                         # 0
        "MASKED-NEW-DIFFERS-MASKED-OLD",  # 1
        "MASKED-NEW-DIFFERS-X",           # 2
        "MASKED-NEW-EQUALS-X",            # 3
        "NEVER",                          # 4
        "NEW-IS-OUTSIDE",                 # 5
        "NEW-IS-WITHIN",                  # 6
        "ONE-EVERY-N"                     # 7
    ],
    "DisplayPresentation": [
        "PRESENTATION-CONTINUOUS",  # 0
        "PRESENTATION-DISCRETE",    # 1
    ],
    "EmphasisFont": [
        "DEFAULT",  # 0
        "MONO",     # 1
    ],
    "EmphasisType": [
        "BOLD",        # 0
        "BOLDITALIC",  # 1
        "ITALIC",      # 2
        "PLAIN",       # 3
    ],
    "EventAcceptanceStatus": [
        "EVENT-ACCEPTANCE-DISABLED",  # 0
        "EVENT-ACCEPTANCE-ENABLED",   # 1
    ],
    "Float": [
        "FLOAT",     # 0
        "NO-FLOAT",  # 1
    ],
    "HandleInvalid": [
        "DONT-INVALIDATE",       # 0
        "EXTERNAL-REPLACEMENT",  # 1
        "KEEP",                  # 2
        "REPLACE",               # 3
    ],
    "HandleOutOfRange": [
        "DEFAULT",
        "EXTERNAL-REPLACEMENT",
        "IGNORE",
        "INVALID",
        "NONE",
        "SATURATE"
    ],
    "HandleOutOfRangeStatus": [
        "INDICATE",            # 0
        "SILENT"               # 1
    ],
    "HandleTerminationAndRestart": [
        "CAN-BE-TERMINATED",                # 0
        "CAN-BE-TERMINATED-AND-RESTARTED",  # 1
        "NO-SUPPORT",                       # 2
    ],
    "HandleTimeout": [
        "NONE",                                   # 0
        "REPLACE",                                # 1
        "REPLACE-BY-TIMEOUT-SUBSTITUTION-VALUE"   # 2
    ],
    "IdentifiableSubTypes": [
        "ABSTRACT-IMPLEMENTATION-DATA-TYPE",             # 0
        "ABSTRACT-IMPLEMENTATION-DATA-TYPE-ELEMENT",     # 1
        "ABSTRACT-PROVIDED-PORT-PROTOTYPE",              # 2
        "ABSTRACT-REQUIRED-PORT-PROTOTYPE",              # 3
        "APPLICATION-ARRAY-DATA-TYPE",                   # 4
        "APPLICATION-ARRAY-ELEMENT",                     # 5
        "APPLICATION-COMPOSITE-DATA-TYPE",               # 6
        "APPLICATION-COMPOSITE-ELEMENT-DATA-PROTOTYPE",  # 7
        "APPLICATION-DATA-TYPE",                         # 8
        "APPLICATION-DEFERRED-DATA-TYPE",                # 9
        "APPLICATION-ERROR",                             # 10
        "APPLICATION-PRIMITIVE-DATA-TYPE",               # 11
        "APPLICATION-RECORD-DATA-TYPE",                  # 12
        "APPLICATION-RECORD-ELEMENT",                    # 13
        "APPLICATION-SW-COMPONENT-TYPE",                 # 14
        "AR-PACKAGE",                                    # 15
        "ARGUMENT-DATA-PROTOTYPE",                       # 16
        "ASYNCHRONOUS-SERVER-CALL-POINT",                # 17
        "ASYNCHRONOUS-SERVER-CALL-RESULT-POINT",         # 18
        "ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT",        # 19
        "AUTOSAR-DATA-PROTOTYPE",                        # 20
        "AUTOSAR-DATA-TYPE",                             # 21
        "BACKGROUND-EVENT",                              # 22
        "BSW-MODULE-ENTRY",                              # 23
        "CLIENT-SERVER-INTERFACE",                       # 24
        "CLIENT-SERVER-OPERATION",                       # 25
        "COMPLEX-DEVICE-DRIVER-SW-COMPONENT-TYPE",       # 26
        "COMPOSITION-SW-COMPONENT-TYPE",                 # 27
        "COMPU-METHOD",                                  # 28
        "CONSTANT-SPECIFICATION",                        # 29
        "CONSTANT-SPECIFICATION-MAPPING-SET",            # 30
        "DATA-CONSTR",                                   # 31
        "DATA-PROTOTYPE",                                # 32
        "DATA-RECEIVE-ERROR-EVENT",                      # 33
        "DATA-RECEIVED-EVENT",                           # 34
        "DATA-SEND-COMPLETED-EVENT",                     # 35
        "DATA-TYPE-MAPPING-SET",                         # 36
        "DATA-WRITE-COMPLETED-EVENT",                    # 37
        "DIAGNOSTIC-EVENT-NEEDS",                        # 38
        "DIAGNOSTIC-VALUE-NEEDS",                        # 39
        "ECU-ABSTRACTION-SW-COMPONENT-TYPE",             # 40
        "E-2-E-PROFILE-COMPATIBILITY-PROPS",             # 41
        "EXCLUSIVE-AREA",                                # 42
        "EXCLUSIVE-AREA-NESTING-ORDER",                  # 43
        "EXTERNAL-TRIGGER-OCCURRED-EVENT",               # 44
        "FUNCTION-INHIBITION-NEEDS",                     # 45
        "IMPLEMENTATION-DATA-TYPE",                      # 46
        "IMPLEMENTATION-DATA-TYPE-ELEMENT",              # 47
        "INIT-EVENT",                                    # 48
        "INTERNAL-TRIGGER-OCCURRED-EVENT",               # 49
        "INTERNAL-TRIGGERING-POINT",                     # 50
        "MODE-DECLARATION",                              # 51
        "MODE-DECLARATION-GROUP",                        # 52
        "MODE-DECLARATION-GROUP-PROTOTYPE",              # 53
        "MODE-SWITCH-INTERFACE",                         # 54
        "MODE-SWITCH-POINT",                             # 55
        "MODE-SWITCHED-ACK-EVENT",                       # 56
        "NV-BLOCK-SW-COMPONENT-TYPE",                    # 57
        "NV-DATA-INTERFACE",                             # 58
        "OPERATION-INVOKED-EVENT",                       # 59
        "OS-TASK-EXECUTION-EVENT",                       # 60
        "P-PORT-PROTOTYPE",                              # 61
        "PARAMETER-DATA-PROTOTYPE",                      # 62
        "PARAMETER-INTERFACE",                           # 63
        "PER-INSTANCE-MEMORY",                           # 64
        "PHYSICAL-DIMENSION",                            # 65
        "PORT-GROUP",                                    # 66
        "PORT-PROTOTYPE",                                # 67
        "PR-PORT-PROTOTYPE",                             # 68
        "R-PORT-PROTOTYPE",                              # 69
        "RUNNABLE-ENTITY",                               # 70
        "SENDER-RECEIVER-INTERFACE",                     # 71
        "SENSOR-ACTUATOR-SW-COMPONENT-TYPE",             # 72
        "SERVICE-PROXY-SW-COMPONENT-TYPE",               # 73
        "SERVICE-SW-COMPONENT-TYPE",                     # 74
        "SUPERVISED-ENTITY-CHECKPOINT-NEEDS",            # 75
        "SW-ADDR-METHOD",                                # 76
        "SW-BASE-TYPE",                                  # 77
        "SW-COMPONENT-PROTOTYPE",                        # 78
        "SWC-IMPLEMENTATION",                            # 79
        "SWC-INTERNAL-BEHAVIOR",                         # 80
        "SWC-MODE-MANAGER-ERROR-EVENT",                  # 81
        "SWC-MODE-SWITCH-EVENT",                         # 82
        "TIMING-EVENT",                                  # 83
        "TRANSFORMER-HARD-ERROR-EVENT",                  # 84
        "TRIGGER",                                       # 85
        "TRIGGER-INTERFACE",                             # 86
        "UNIT",                                          # 87
        "VARIABLE-ACCESS",                               # 88
        "VARIABLE-DATA-PROTOTYPE",                       # 89
    ],
    "IntervalType": [
        "CLOSED",  # 0
        "OPEN"  # 1
    ],
    "KeepWithPrevious": [
        "KEEP",  # 0
        "NO-KEEP",  # 1
    ],
    "Language": [
        "AA",  # 0
        "AB",  # 1
        "AF",  # 2
        "AM",  # 3
        "AR",  # 4
        "AS",  # 5
        "AY",  # 6
        "AZ",  # 7
        "BA",  # 8
        "BE",  # 9
        "BG",  # 10
        "BH",  # 11
        "BI",  # 12
        "BN",  # 13
        "BO",  # 14
        "BR",  # 15
        "CA",  # 16
        "CO",  # 17
        "CS",  # 18
        "CY",  # 19
        "DA",  # 20
        "DE",  # 21
        "DZ",  # 22
        "EL",  # 23
        "EN",  # 24
        "EO",  # 25
        "ES",  # 26
        "ET",  # 27
        "EU",  # 28
        "FA",  # 29
        "FI",  # 30
        "FJ",  # 31
        "FO",  # 32
        "FOR-ALL",  # 33
        "FR",  # 34
        "FY",  # 35
        "GA",  # 36
        "GD",  # 37
        "GL",  # 38
        "GN",  # 39
        "GU",  # 40
        "HA",  # 41
        "HI",  # 42
        "HR",  # 43
        "HU",  # 44
        "HY",  # 45
        "IA",  # 46
        "IE",  # 47
        "IK",  # 48
        "IN",  # 49
        "IS",  # 50
        "IT",  # 51
        "IW",  # 52
        "JA",  # 53
        "JI",  # 54
        "JW",  # 55
        "KA",  # 56
        "KK",  # 57
        "KL",  # 58
        "KM",  # 59
        "KN",  # 60
        "KO",  # 61
        "KS",  # 62
        "KU",  # 63
        "KY",  # 64
        "LA",  # 65
        "LN",  # 66
        "LO",  # 67
        "LT",  # 68
        "LV",  # 69
        "MG",  # 70
        "MI",  # 71
        "MK",  # 72
        "ML",  # 73
        "MN",  # 74
        "MO",  # 75
        "MR",  # 76
        "MS",  # 77
        "MT",  # 78
        "MY",  # 79
        "NA",  # 80
        "NE",  # 81
        "NL",  # 82
        "NO",  # 83
        "OC",  # 84
        "OM",  # 85
        "OR",  # 86
        "PA",  # 87
        "PL",  # 88
        "PS",  # 89
        "PT",  # 90
        "QU",  # 91
        "RM",  # 92
        "RN",  # 93
        "RO",  # 94
        "RU",  # 95
        "RW",  # 96
        "SA",  # 97
        "SD",  # 98
        "SG",  # 99
        "SH",  # 100
        "SI",  # 101
        "SK",  # 102
        "SL",  # 103
        "SM",  # 104
        "SN",  # 105
        "SO",  # 106
        "SQ",  # 107
        "SR",  # 108
        "SS",  # 109
        "ST",  # 110
        "SU",  # 111
        "SV",  # 112
        "SW",  # 113
        "TA",  # 114
        "TE",  # 115
        "TG",  # 116
        "TH",  # 117
        "TI",  # 118
        "TK",  # 119
        "TL",  # 120
        "TN",  # 121
        "TO",  # 122
        "TR",  # 123
        "TS",  # 124
        "TT",  # 125
        "TW",  # 126
        "UK",  # 127
        "UR",  # 128
        "UZ",  # 129
        "VI",  # 130
        "VO",  # 131
        "WO",  # 132
        "XH",  # 133
        "YO",  # 134
        "ZH",  # 135
        "ZU",  # 136
    ],
    "MaxCommMode": [
        "FULL",    # 0
        "NONE",    # 1
        "SILENT",  # 2
    ],
    "ModeActivationKind": [
        "ON-ENTRY",           # 0
        "ON-EXIT",            # 1
        "ON-TRANSITION",      # 2
    ],
    "ModeErrorReactionPolicy": [
        "DEFAULT-MODE",  # 0
        "LAST-MODE"      # 1
    ],
    "Monotony": [
        "DECREASING",           # 0
        "INCREASING",           # 1
        "MONOTONOUS",           # 2
        "NO-MONOTONY",          # 3
        "STRICTLY-DECREASING",  # 4
        "STRICTLY-INCREASING",  # 5
        "STRICT-MONOTONOUS",    # 6
    ],
    "NvBlockNeedsReliability": [
        "ERROR-CORRECTION",  # 0
        "ERROR-DETECTION",   # 1
        "NO-PROTECTION",     # 2
    ],
    "NvBlockNeedsWritingPriority": [
        "HIGH",    # 0
        "LOW",     # 1
        "MEDIUM",  # 2
    ],
    "ObdRatioConnectionKind": [
        "API-USE",   # 0
        "OBSERVER",  # 1
    ],
    "OperationCycleType": [
        "IGNITION",  # 0
        "OBD-DCY",   # 1
        "OTHER",     # 2
        "POWER",     # 3
        "TIME",      # 4
        "WARMUP",    # 5
    ],
    "PageBreak": [
        "BREAK",     # 0
        "NO-BREAK",  # 1
    ],
    "PageWide": [
        "NO-PGWIDE",  # 0
        "PGWIDE",     # 1
    ],
    "RamBlockStatusControl": [
        "API",             # 0
        "NV-RAM-MANAGER",  # 1
    ],
    "ReentrancyLevel": [
        "MULTICORE-REENTRANT",   # 0
        "NON-REENTRANT",         # 1
        "SINGLE-CORE-REENTRANT"  # 2
    ],
    "ReportBehavior": [
        "REPORT-AFTER-INIT",   # 0
        "REPORT-BEFORE-INIT",  # 1
    ],
    "RteApiReturnValueProvision": [
        "RETURN-VALUE-PROVIDED",    # 0
        "NO-RETURN-VALUE-PROVIDED"  # 1
    ],
    "ScaleConstraintValidity": [
        "NOT-AVAILABLE",  # 0
        "NOT-DEFINED",    # 1
        "NOT-VALID",      # 2
        "VALID"           # 3
    ],
    "ServerArgImplPolicy": [
        "USE-ARGUMENT-TYPE",  # 0
        None,                 # 1 (removed)
        "USE-VOID",           # 2
    ],
    "ServiceDiagnosticRelevance": [
        "IS-NOT-RELEVANT",  # 0
        "IS-RELEVANT",      # 1
    ],
    "StorageConditionStatus": [
        "EVENT-STORAGE-DISABLED",  # 0
        "EVENT-STORAGE-ENABLED",   # 1
    ],
    "SupportBufferLocking": [
        "DOES-NOT-SUPPORT-BUFFER-LOCKING",  # 0
        "SUPPORTS-BUFFER-LOCKING"           # 1
    ],
    "SwCalibrationAccess": [
        "NOT-ACCESSIBLE",  # 0
        "READ-ONLY",       # 1
        "READ-WRITE"       # 2
    ],
    "SwImplPolicy": [
        "CONST",              # 0
        "FIXED",              # 1
        "MEASUREMENT-POINT",  # 2
        "QUEUED",             # 3
        "STANDARD"            # 4
    ],
    "TransmissionMode": [
        "CYCLIC",                # 0
        "CYCLIC-AND-ON-CHANGE",  # 1
        "TRIGGERED"              # 2
    ],
    "VariableAccessScope": [
        "COMMUNICATION-INTER-ECU",        # 0
        "COMMUNICATION-INTRA-PARTITION",  # 1
        "INTER-PARTITION-INTRA-ECU",      # 2
    ],
    "VerificationStatusIndicationMode": [
        "FAILURE-AND-SUCCESS",  # 0
        "FAILURE-ONLY",         # 1
    ]
}


def enum_to_xml(enum_item: Enum, schema_version=ar_base.DEFAULT_SCHEMA_VERSION):
    """
    Converts enum value back to XML
    """
    enum_type_name = enum_item.__class__.__name__
    xml_mapping = enum_to_xml_map[enum_type_name]
    entry = xml_mapping[enum_item.value]
    if isinstance(entry, str):
        return entry
    elif isinstance(entry, VersionedTextValue):
        if schema_version not in entry.valid_versions:
            raise ar_exception.VersionError(f"'{enum_item}'")
        return entry.value
    raise NotImplementedError("Multiple entry support not yet implemented")


str_to_enum_map = {
    "PackageRole": {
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
}


def str_to_package_role(name: str) -> PackageRole:
    """
    Convert string to PackageRole Enum
    """
    return str_to_enum_map["PackageRole"][name]
