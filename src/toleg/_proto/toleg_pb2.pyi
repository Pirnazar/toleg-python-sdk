from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class AgsAccountPB(_message.Message):
    __slots__ = ("name", "phone", "address", "accountId", "discount", "agreements")
    NAME_FIELD_NUMBER: _ClassVar[int]
    PHONE_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_FIELD_NUMBER: _ClassVar[int]
    ACCOUNTID_FIELD_NUMBER: _ClassVar[int]
    DISCOUNT_FIELD_NUMBER: _ClassVar[int]
    AGREEMENTS_FIELD_NUMBER: _ClassVar[int]
    name: str
    phone: str
    address: str
    accountId: str
    discount: AgsDiscountPB
    agreements: _containers.RepeatedCompositeFieldContainer[AgsAgreementPB]
    def __init__(self, name: _Optional[str] = ..., phone: _Optional[str] = ..., address: _Optional[str] = ..., accountId: _Optional[str] = ..., discount: _Optional[_Union[AgsDiscountPB, _Mapping]] = ..., agreements: _Optional[_Iterable[_Union[AgsAgreementPB, _Mapping]]] = ...) -> None: ...

class AgsAgr(_message.Message):
    __slots__ = ("agreementUuid", "balance", "cashtype")
    AGREEMENTUUID_FIELD_NUMBER: _ClassVar[int]
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    CASHTYPE_FIELD_NUMBER: _ClassVar[int]
    agreementUuid: str
    balance: float
    cashtype: str
    def __init__(self, agreementUuid: _Optional[str] = ..., balance: _Optional[float] = ..., cashtype: _Optional[str] = ...) -> None: ...

class AgsAgreementPB(_message.Message):
    __slots__ = ("agreement", "payments", "group")
    AGREEMENT_FIELD_NUMBER: _ClassVar[int]
    PAYMENTS_FIELD_NUMBER: _ClassVar[int]
    GROUP_FIELD_NUMBER: _ClassVar[int]
    agreement: AgsAgr
    payments: _containers.RepeatedCompositeFieldContainer[AgsPaymentPB]
    group: _containers.RepeatedCompositeFieldContainer[AgsGroupPB]
    def __init__(self, agreement: _Optional[_Union[AgsAgr, _Mapping]] = ..., payments: _Optional[_Iterable[_Union[AgsPaymentPB, _Mapping]]] = ..., group: _Optional[_Iterable[_Union[AgsGroupPB, _Mapping]]] = ...) -> None: ...

class AgsDiscountPB(_message.Message):
    __slots__ = ("fromDate", "toDate", "discounttype")
    FROMDATE_FIELD_NUMBER: _ClassVar[int]
    TODATE_FIELD_NUMBER: _ClassVar[int]
    DISCOUNTTYPE_FIELD_NUMBER: _ClassVar[int]
    fromDate: str
    toDate: str
    discounttype: AgsDiscountTypePB
    def __init__(self, fromDate: _Optional[str] = ..., toDate: _Optional[str] = ..., discounttype: _Optional[_Union[AgsDiscountTypePB, _Mapping]] = ...) -> None: ...

class AgsDiscountTypePB(_message.Message):
    __slots__ = ("name", "type", "amount")
    NAME_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    name: str
    type: str
    amount: str
    def __init__(self, name: _Optional[str] = ..., type: _Optional[str] = ..., amount: _Optional[str] = ...) -> None: ...

class AgsGroupPB(_message.Message):
    __slots__ = ("groupUuid", "type", "login", "sumOfPaidCharges", "tarif", "lastValue", "sumOfUnpaidCharges")
    GROUPUUID_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    LOGIN_FIELD_NUMBER: _ClassVar[int]
    SUMOFPAIDCHARGES_FIELD_NUMBER: _ClassVar[int]
    TARIF_FIELD_NUMBER: _ClassVar[int]
    LASTVALUE_FIELD_NUMBER: _ClassVar[int]
    SUMOFUNPAIDCHARGES_FIELD_NUMBER: _ClassVar[int]
    groupUuid: str
    type: str
    login: str
    sumOfPaidCharges: float
    tarif: AgsTarifPB
    lastValue: AgsLastValuePB
    sumOfUnpaidCharges: float
    def __init__(self, groupUuid: _Optional[str] = ..., type: _Optional[str] = ..., login: _Optional[str] = ..., sumOfPaidCharges: _Optional[float] = ..., tarif: _Optional[_Union[AgsTarifPB, _Mapping]] = ..., lastValue: _Optional[_Union[AgsLastValuePB, _Mapping]] = ..., sumOfUnpaidCharges: _Optional[float] = ...) -> None: ...

class AgsLastValuePB(_message.Message):
    __slots__ = ("toValue", "toDate")
    TOVALUE_FIELD_NUMBER: _ClassVar[int]
    TODATE_FIELD_NUMBER: _ClassVar[int]
    toValue: float
    toDate: str
    def __init__(self, toValue: _Optional[float] = ..., toDate: _Optional[str] = ...) -> None: ...

class AgsPaymentPB(_message.Message):
    __slots__ = ("amount", "createdAt", "paytype")
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    CREATEDAT_FIELD_NUMBER: _ClassVar[int]
    PAYTYPE_FIELD_NUMBER: _ClassVar[int]
    amount: float
    createdAt: str
    paytype: str
    def __init__(self, amount: _Optional[float] = ..., createdAt: _Optional[str] = ..., paytype: _Optional[str] = ...) -> None: ...

class AgsTarifPB(_message.Message):
    __slots__ = ("name", "type", "price", "onRead")
    NAME_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    ONREAD_FIELD_NUMBER: _ClassVar[int]
    name: str
    type: str
    price: float
    onRead: int
    def __init__(self, name: _Optional[str] = ..., type: _Optional[str] = ..., price: _Optional[float] = ..., onRead: _Optional[int] = ...) -> None: ...

class AgsReqPB(_message.Message):
    __slots__ = ("apartmentId", "agreementUuid", "name", "address", "groupUuids", "amount", "card", "account", "authNumber", "orderId", "authCode", "errorCode", "msgTitle", "msg", "redirected", "href", "redirectLink")
    APARTMENTID_FIELD_NUMBER: _ClassVar[int]
    AGREEMENTUUID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_FIELD_NUMBER: _ClassVar[int]
    GROUPUUIDS_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    ACCOUNT_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    REDIRECTED_FIELD_NUMBER: _ClassVar[int]
    HREF_FIELD_NUMBER: _ClassVar[int]
    REDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    apartmentId: str
    agreementUuid: str
    name: str
    address: str
    groupUuids: _containers.RepeatedScalarFieldContainer[str]
    amount: int
    card: CardPB
    account: AgsAccountPB
    authNumber: str
    orderId: int
    authCode: int
    errorCode: int
    msgTitle: str
    msg: str
    redirected: bool
    href: str
    redirectLink: str
    def __init__(self, apartmentId: _Optional[str] = ..., agreementUuid: _Optional[str] = ..., name: _Optional[str] = ..., address: _Optional[str] = ..., groupUuids: _Optional[_Iterable[str]] = ..., amount: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., account: _Optional[_Union[AgsAccountPB, _Mapping]] = ..., authNumber: _Optional[str] = ..., orderId: _Optional[int] = ..., authCode: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., redirected: _Optional[bool] = ..., href: _Optional[str] = ..., redirectLink: _Optional[str] = ...) -> None: ...

class AlemtvClientPB(_message.Message):
    __slots__ = ("cardnumber", "packet", "start", "end", "devices")
    CARDNUMBER_FIELD_NUMBER: _ClassVar[int]
    PACKET_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    DEVICES_FIELD_NUMBER: _ClassVar[int]
    cardnumber: str
    packet: str
    start: str
    end: str
    devices: int
    def __init__(self, cardnumber: _Optional[str] = ..., packet: _Optional[str] = ..., start: _Optional[str] = ..., end: _Optional[str] = ..., devices: _Optional[int] = ...) -> None: ...

class AlemtvReqPB(_message.Message):
    __slots__ = ("cardnumber", "packet", "period", "card", "clients", "tariffs", "authNumber", "orderId", "authCode", "errorCode", "msgTitle", "msg", "redirected", "href", "redirectLink", "dalemLogin")
    CARDNUMBER_FIELD_NUMBER: _ClassVar[int]
    PACKET_FIELD_NUMBER: _ClassVar[int]
    PERIOD_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    CLIENTS_FIELD_NUMBER: _ClassVar[int]
    TARIFFS_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    REDIRECTED_FIELD_NUMBER: _ClassVar[int]
    HREF_FIELD_NUMBER: _ClassVar[int]
    REDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    DALEMLOGIN_FIELD_NUMBER: _ClassVar[int]
    cardnumber: int
    packet: str
    period: int
    card: CardPB
    clients: _containers.RepeatedCompositeFieldContainer[AlemtvClientPB]
    tariffs: _containers.RepeatedCompositeFieldContainer[AlemtvTariffPB]
    authNumber: str
    orderId: int
    authCode: int
    errorCode: int
    msgTitle: str
    msg: str
    redirected: bool
    href: str
    redirectLink: str
    dalemLogin: str
    def __init__(self, cardnumber: _Optional[int] = ..., packet: _Optional[str] = ..., period: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., clients: _Optional[_Iterable[_Union[AlemtvClientPB, _Mapping]]] = ..., tariffs: _Optional[_Iterable[_Union[AlemtvTariffPB, _Mapping]]] = ..., authNumber: _Optional[str] = ..., orderId: _Optional[int] = ..., authCode: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., redirected: _Optional[bool] = ..., href: _Optional[str] = ..., redirectLink: _Optional[str] = ..., dalemLogin: _Optional[str] = ...) -> None: ...

class AlemtvTariffPB(_message.Message):
    __slots__ = ("packet", "price", "description", "maxPeriod")
    PACKET_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    MAXPERIOD_FIELD_NUMBER: _ClassVar[int]
    packet: str
    price: str
    description: str
    maxPeriod: int
    def __init__(self, packet: _Optional[str] = ..., price: _Optional[str] = ..., description: _Optional[str] = ..., maxPeriod: _Optional[int] = ...) -> None: ...

class BalancePB(_message.Message):
    __slots__ = ("amount", "currency", "msgTitle", "msg", "errorCode", "tariffInfo")
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    TARIFFINFO_FIELD_NUMBER: _ClassVar[int]
    amount: str
    currency: str
    msgTitle: str
    msg: str
    errorCode: int
    tariffInfo: str
    def __init__(self, amount: _Optional[str] = ..., currency: _Optional[str] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., errorCode: _Optional[int] = ..., tariffInfo: _Optional[str] = ...) -> None: ...

class BeletBalanceOrderPB(_message.Message):
    __slots__ = ("phone", "amount", "card", "orderId", "authNumber", "authCode", "errorCode", "msgTitle", "msg", "redirected", "href", "redirectLink", "beletRedirectLink")
    PHONE_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    REDIRECTED_FIELD_NUMBER: _ClassVar[int]
    HREF_FIELD_NUMBER: _ClassVar[int]
    REDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    BELETREDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    phone: str
    amount: int
    card: CardPB
    orderId: int
    authNumber: str
    authCode: int
    errorCode: int
    msgTitle: str
    msg: str
    redirected: bool
    href: str
    redirectLink: str
    beletRedirectLink: str
    def __init__(self, phone: _Optional[str] = ..., amount: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., orderId: _Optional[int] = ..., authNumber: _Optional[str] = ..., authCode: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., redirected: _Optional[bool] = ..., href: _Optional[str] = ..., redirectLink: _Optional[str] = ..., beletRedirectLink: _Optional[str] = ...) -> None: ...

class BeletBalanceRecommendation(_message.Message):
    __slots__ = ("title", "value")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    title: str
    value: int
    def __init__(self, title: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...

class BeletBalanceRecommendations(_message.Message):
    __slots__ = ("recommendations", "customAmount")
    RECOMMENDATIONS_FIELD_NUMBER: _ClassVar[int]
    CUSTOMAMOUNT_FIELD_NUMBER: _ClassVar[int]
    recommendations: _containers.RepeatedCompositeFieldContainer[BeletBalanceRecommendation]
    customAmount: bool
    def __init__(self, recommendations: _Optional[_Iterable[_Union[BeletBalanceRecommendation, _Mapping]]] = ..., customAmount: _Optional[bool] = ...) -> None: ...

class BMOrderPB(_message.Message):
    __slots__ = ("phone", "tariffId", "card", "orderId", "authNumber", "authCode", "errorCode", "msgTitle", "msg", "redirected", "href", "redirectLink", "beletRedirectLink")
    PHONE_FIELD_NUMBER: _ClassVar[int]
    TARIFFID_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    REDIRECTED_FIELD_NUMBER: _ClassVar[int]
    HREF_FIELD_NUMBER: _ClassVar[int]
    REDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    BELETREDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    phone: str
    tariffId: int
    card: CardPB
    orderId: int
    authNumber: str
    authCode: int
    errorCode: int
    msgTitle: str
    msg: str
    redirected: bool
    href: str
    redirectLink: str
    beletRedirectLink: str
    def __init__(self, phone: _Optional[str] = ..., tariffId: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., orderId: _Optional[int] = ..., authNumber: _Optional[str] = ..., authCode: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., redirected: _Optional[bool] = ..., href: _Optional[str] = ..., redirectLink: _Optional[str] = ..., beletRedirectLink: _Optional[str] = ...) -> None: ...

class BMTariffPB(_message.Message):
    __slots__ = ("id", "planName", "planDescription", "price", "durationDays")
    ID_FIELD_NUMBER: _ClassVar[int]
    PLANNAME_FIELD_NUMBER: _ClassVar[int]
    PLANDESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    DURATIONDAYS_FIELD_NUMBER: _ClassVar[int]
    id: int
    planName: str
    planDescription: str
    price: int
    durationDays: int
    def __init__(self, id: _Optional[int] = ..., planName: _Optional[str] = ..., planDescription: _Optional[str] = ..., price: _Optional[int] = ..., durationDays: _Optional[int] = ...) -> None: ...

class BMTariffsPB(_message.Message):
    __slots__ = ("tariffs",)
    TARIFFS_FIELD_NUMBER: _ClassVar[int]
    tariffs: _containers.RepeatedCompositeFieldContainer[BMTariffPB]
    def __init__(self, tariffs: _Optional[_Iterable[_Union[BMTariffPB, _Mapping]]] = ...) -> None: ...

class CardPB(_message.Message):
    __slots__ = ("id", "number", "month", "year", "holder", "cvc", "bankType")
    ID_FIELD_NUMBER: _ClassVar[int]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    MONTH_FIELD_NUMBER: _ClassVar[int]
    YEAR_FIELD_NUMBER: _ClassVar[int]
    HOLDER_FIELD_NUMBER: _ClassVar[int]
    CVC_FIELD_NUMBER: _ClassVar[int]
    BANKTYPE_FIELD_NUMBER: _ClassVar[int]
    id: int
    number: str
    month: str
    year: str
    holder: str
    cvc: str
    bankType: str
    def __init__(self, id: _Optional[int] = ..., number: _Optional[str] = ..., month: _Optional[str] = ..., year: _Optional[str] = ..., holder: _Optional[str] = ..., cvc: _Optional[str] = ..., bankType: _Optional[str] = ...) -> None: ...

class ElectricityAccountPB(_message.Message):
    __slots__ = ("accountNumber", "owner", "address", "balance", "debt", "isBlocked", "meterNumber", "lastReadingValue", "lastReadingAt", "warning", "commission", "errorCode", "msgTitle", "msg")
    ACCOUNTNUMBER_FIELD_NUMBER: _ClassVar[int]
    OWNER_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_FIELD_NUMBER: _ClassVar[int]
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    DEBT_FIELD_NUMBER: _ClassVar[int]
    ISBLOCKED_FIELD_NUMBER: _ClassVar[int]
    METERNUMBER_FIELD_NUMBER: _ClassVar[int]
    LASTREADINGVALUE_FIELD_NUMBER: _ClassVar[int]
    LASTREADINGAT_FIELD_NUMBER: _ClassVar[int]
    WARNING_FIELD_NUMBER: _ClassVar[int]
    COMMISSION_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    accountNumber: str
    owner: str
    address: str
    balance: int
    debt: int
    isBlocked: bool
    meterNumber: str
    lastReadingValue: int
    lastReadingAt: str
    warning: str
    commission: int
    errorCode: int
    msgTitle: str
    msg: str
    def __init__(self, accountNumber: _Optional[str] = ..., owner: _Optional[str] = ..., address: _Optional[str] = ..., balance: _Optional[int] = ..., debt: _Optional[int] = ..., isBlocked: _Optional[bool] = ..., meterNumber: _Optional[str] = ..., lastReadingValue: _Optional[int] = ..., lastReadingAt: _Optional[str] = ..., warning: _Optional[str] = ..., commission: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class ElectricityOrderPB(_message.Message):
    __slots__ = ("account", "amount", "readingValue", "card", "orderId", "authNumber", "authCode", "errorCode", "msgTitle", "msg", "commission", "partnerFee", "charged", "ownerName", "ownerAddress", "tariff")
    ACCOUNT_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    READINGVALUE_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    COMMISSION_FIELD_NUMBER: _ClassVar[int]
    PARTNERFEE_FIELD_NUMBER: _ClassVar[int]
    CHARGED_FIELD_NUMBER: _ClassVar[int]
    OWNERNAME_FIELD_NUMBER: _ClassVar[int]
    OWNERADDRESS_FIELD_NUMBER: _ClassVar[int]
    TARIFF_FIELD_NUMBER: _ClassVar[int]
    account: str
    amount: int
    readingValue: int
    card: CardPB
    orderId: int
    authNumber: str
    authCode: int
    errorCode: int
    msgTitle: str
    msg: str
    commission: int
    partnerFee: int
    charged: int
    ownerName: str
    ownerAddress: str
    tariff: str
    def __init__(self, account: _Optional[str] = ..., amount: _Optional[int] = ..., readingValue: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., orderId: _Optional[int] = ..., authNumber: _Optional[str] = ..., authCode: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., commission: _Optional[int] = ..., partnerFee: _Optional[int] = ..., charged: _Optional[int] = ..., ownerName: _Optional[str] = ..., ownerAddress: _Optional[str] = ..., tariff: _Optional[str] = ...) -> None: ...

class ElectricityQuotePB(_message.Message):
    __slots__ = ("accountNumber", "owner", "address", "isBlocked", "previousReadingValue", "previousReadingAt", "readingValue", "consumption", "coilMultiplier", "tariffName", "price", "discountPercentage", "charge", "debt", "credit", "totalToPay", "commission", "bankFee", "partnerFee", "charged", "warning", "errorCode", "msgTitle", "msg")
    ACCOUNTNUMBER_FIELD_NUMBER: _ClassVar[int]
    OWNER_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_FIELD_NUMBER: _ClassVar[int]
    ISBLOCKED_FIELD_NUMBER: _ClassVar[int]
    PREVIOUSREADINGVALUE_FIELD_NUMBER: _ClassVar[int]
    PREVIOUSREADINGAT_FIELD_NUMBER: _ClassVar[int]
    READINGVALUE_FIELD_NUMBER: _ClassVar[int]
    CONSUMPTION_FIELD_NUMBER: _ClassVar[int]
    COILMULTIPLIER_FIELD_NUMBER: _ClassVar[int]
    TARIFFNAME_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    DISCOUNTPERCENTAGE_FIELD_NUMBER: _ClassVar[int]
    CHARGE_FIELD_NUMBER: _ClassVar[int]
    DEBT_FIELD_NUMBER: _ClassVar[int]
    CREDIT_FIELD_NUMBER: _ClassVar[int]
    TOTALTOPAY_FIELD_NUMBER: _ClassVar[int]
    COMMISSION_FIELD_NUMBER: _ClassVar[int]
    BANKFEE_FIELD_NUMBER: _ClassVar[int]
    PARTNERFEE_FIELD_NUMBER: _ClassVar[int]
    CHARGED_FIELD_NUMBER: _ClassVar[int]
    WARNING_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    accountNumber: str
    owner: str
    address: str
    isBlocked: bool
    previousReadingValue: int
    previousReadingAt: str
    readingValue: int
    consumption: int
    coilMultiplier: float
    tariffName: str
    price: int
    discountPercentage: float
    charge: int
    debt: int
    credit: int
    totalToPay: int
    commission: int
    bankFee: int
    partnerFee: int
    charged: int
    warning: str
    errorCode: int
    msgTitle: str
    msg: str
    def __init__(self, accountNumber: _Optional[str] = ..., owner: _Optional[str] = ..., address: _Optional[str] = ..., isBlocked: _Optional[bool] = ..., previousReadingValue: _Optional[int] = ..., previousReadingAt: _Optional[str] = ..., readingValue: _Optional[int] = ..., consumption: _Optional[int] = ..., coilMultiplier: _Optional[float] = ..., tariffName: _Optional[str] = ..., price: _Optional[int] = ..., discountPercentage: _Optional[float] = ..., charge: _Optional[int] = ..., debt: _Optional[int] = ..., credit: _Optional[int] = ..., totalToPay: _Optional[int] = ..., commission: _Optional[int] = ..., bankFee: _Optional[int] = ..., partnerFee: _Optional[int] = ..., charged: _Optional[int] = ..., warning: _Optional[str] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class FeedbackPB(_message.Message):
    __slots__ = ("title", "text", "msgTitle", "msg")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    title: str
    text: str
    msgTitle: str
    msg: str
    def __init__(self, title: _Optional[str] = ..., text: _Optional[str] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class AccountPB(_message.Message):
    __slots__ = ("name", "phone", "address", "accountId", "agreements", "etrap", "owner", "discount")
    NAME_FIELD_NUMBER: _ClassVar[int]
    PHONE_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_FIELD_NUMBER: _ClassVar[int]
    ACCOUNTID_FIELD_NUMBER: _ClassVar[int]
    AGREEMENTS_FIELD_NUMBER: _ClassVar[int]
    ETRAP_FIELD_NUMBER: _ClassVar[int]
    OWNER_FIELD_NUMBER: _ClassVar[int]
    DISCOUNT_FIELD_NUMBER: _ClassVar[int]
    name: str
    phone: str
    address: str
    accountId: str
    agreements: _containers.RepeatedCompositeFieldContainer[AgreementPB]
    etrap: EtrapPB
    owner: str
    discount: DiscountPB
    def __init__(self, name: _Optional[str] = ..., phone: _Optional[str] = ..., address: _Optional[str] = ..., accountId: _Optional[str] = ..., agreements: _Optional[_Iterable[_Union[AgreementPB, _Mapping]]] = ..., etrap: _Optional[_Union[EtrapPB, _Mapping]] = ..., owner: _Optional[str] = ..., discount: _Optional[_Union[DiscountPB, _Mapping]] = ...) -> None: ...

class AgrPB(_message.Message):
    __slots__ = ("agreementUuid", "service", "balance", "tariff", "cashtype")
    AGREEMENTUUID_FIELD_NUMBER: _ClassVar[int]
    SERVICE_FIELD_NUMBER: _ClassVar[int]
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    TARIFF_FIELD_NUMBER: _ClassVar[int]
    CASHTYPE_FIELD_NUMBER: _ClassVar[int]
    agreementUuid: str
    service: str
    balance: float
    tariff: TariffPB
    cashtype: str
    def __init__(self, agreementUuid: _Optional[str] = ..., service: _Optional[str] = ..., balance: _Optional[float] = ..., tariff: _Optional[_Union[TariffPB, _Mapping]] = ..., cashtype: _Optional[str] = ...) -> None: ...

class AgreementPB(_message.Message):
    __slots__ = ("agreement", "payments")
    AGREEMENT_FIELD_NUMBER: _ClassVar[int]
    PAYMENTS_FIELD_NUMBER: _ClassVar[int]
    agreement: AgrPB
    payments: _containers.RepeatedCompositeFieldContainer[PaymentPB]
    def __init__(self, agreement: _Optional[_Union[AgrPB, _Mapping]] = ..., payments: _Optional[_Iterable[_Union[PaymentPB, _Mapping]]] = ...) -> None: ...

class DiscountPB(_message.Message):
    __slots__ = ("fromDate", "toDate", "discounttype")
    FROMDATE_FIELD_NUMBER: _ClassVar[int]
    TODATE_FIELD_NUMBER: _ClassVar[int]
    DISCOUNTTYPE_FIELD_NUMBER: _ClassVar[int]
    fromDate: str
    toDate: str
    discounttype: DiscountTypePB
    def __init__(self, fromDate: _Optional[str] = ..., toDate: _Optional[str] = ..., discounttype: _Optional[_Union[DiscountTypePB, _Mapping]] = ...) -> None: ...

class DiscountTypePB(_message.Message):
    __slots__ = ("name", "type", "amount")
    NAME_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    name: str
    type: str
    amount: str
    def __init__(self, name: _Optional[str] = ..., type: _Optional[str] = ..., amount: _Optional[str] = ...) -> None: ...

class EtrapPB(_message.Message):
    __slots__ = ("id", "name")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    id: int
    name: str
    def __init__(self, id: _Optional[int] = ..., name: _Optional[str] = ...) -> None: ...

class PaymentPB(_message.Message):
    __slots__ = ("amount", "createdAt", "paytype")
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    CREATEDAT_FIELD_NUMBER: _ClassVar[int]
    PAYTYPE_FIELD_NUMBER: _ClassVar[int]
    amount: float
    createdAt: str
    paytype: str
    def __init__(self, amount: _Optional[float] = ..., createdAt: _Optional[str] = ..., paytype: _Optional[str] = ...) -> None: ...

class TariffPB(_message.Message):
    __slots__ = ("name", "price", "manual", "description")
    NAME_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    MANUAL_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    name: str
    price: float
    manual: int
    description: str
    def __init__(self, name: _Optional[str] = ..., price: _Optional[float] = ..., manual: _Optional[int] = ..., description: _Optional[str] = ...) -> None: ...

class JetReqPB(_message.Message):
    __slots__ = ("apartmentId", "agreementUuid", "name", "address", "agreementType", "etrapId", "etrapName", "amount", "card", "account", "authNumber", "orderId", "authCode", "errorCode", "msgTitle", "msg", "redirected", "href", "redirectLink")
    APARTMENTID_FIELD_NUMBER: _ClassVar[int]
    AGREEMENTUUID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_FIELD_NUMBER: _ClassVar[int]
    AGREEMENTTYPE_FIELD_NUMBER: _ClassVar[int]
    ETRAPID_FIELD_NUMBER: _ClassVar[int]
    ETRAPNAME_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    ACCOUNT_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    REDIRECTED_FIELD_NUMBER: _ClassVar[int]
    HREF_FIELD_NUMBER: _ClassVar[int]
    REDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    apartmentId: str
    agreementUuid: str
    name: str
    address: str
    agreementType: str
    etrapId: int
    etrapName: str
    amount: int
    card: CardPB
    account: AccountPB
    authNumber: str
    orderId: int
    authCode: int
    errorCode: int
    msgTitle: str
    msg: str
    redirected: bool
    href: str
    redirectLink: str
    def __init__(self, apartmentId: _Optional[str] = ..., agreementUuid: _Optional[str] = ..., name: _Optional[str] = ..., address: _Optional[str] = ..., agreementType: _Optional[str] = ..., etrapId: _Optional[int] = ..., etrapName: _Optional[str] = ..., amount: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., account: _Optional[_Union[AccountPB, _Mapping]] = ..., authNumber: _Optional[str] = ..., orderId: _Optional[int] = ..., authCode: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., redirected: _Optional[bool] = ..., href: _Optional[str] = ..., redirectLink: _Optional[str] = ...) -> None: ...

class NotificationPB(_message.Message):
    __slots__ = ("id", "title", "message", "date")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    DATE_FIELD_NUMBER: _ClassVar[int]
    id: int
    title: str
    message: str
    date: str
    def __init__(self, id: _Optional[int] = ..., title: _Optional[str] = ..., message: _Optional[str] = ..., date: _Optional[str] = ...) -> None: ...

class NotificationsPB(_message.Message):
    __slots__ = ("notifications",)
    NOTIFICATIONS_FIELD_NUMBER: _ClassVar[int]
    notifications: _containers.RepeatedCompositeFieldContainer[NotificationPB]
    def __init__(self, notifications: _Optional[_Iterable[_Union[NotificationPB, _Mapping]]] = ...) -> None: ...

class NowcaCheckPB(_message.Message):
    __slots__ = ("phone", "isActive", "premiumUntil", "errorCode", "msgTitle", "msg")
    PHONE_FIELD_NUMBER: _ClassVar[int]
    ISACTIVE_FIELD_NUMBER: _ClassVar[int]
    PREMIUMUNTIL_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    phone: str
    isActive: bool
    premiumUntil: str
    errorCode: int
    msgTitle: str
    msg: str
    def __init__(self, phone: _Optional[str] = ..., isActive: _Optional[bool] = ..., premiumUntil: _Optional[str] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class NowcaOrderPB(_message.Message):
    __slots__ = ("phone", "tariffId", "card", "orderId", "authNumber", "authCode", "amount", "errorCode", "msgTitle", "msg")
    PHONE_FIELD_NUMBER: _ClassVar[int]
    TARIFFID_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    phone: str
    tariffId: int
    card: CardPB
    orderId: int
    authNumber: str
    authCode: int
    amount: int
    errorCode: int
    msgTitle: str
    msg: str
    def __init__(self, phone: _Optional[str] = ..., tariffId: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., orderId: _Optional[int] = ..., authNumber: _Optional[str] = ..., authCode: _Optional[int] = ..., amount: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class NowcaTariffPB(_message.Message):
    __slots__ = ("id", "name", "days", "price")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    DAYS_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    id: int
    name: str
    days: int
    price: int
    def __init__(self, id: _Optional[int] = ..., name: _Optional[str] = ..., days: _Optional[int] = ..., price: _Optional[int] = ...) -> None: ...

class NowcaTariffsPB(_message.Message):
    __slots__ = ("tariffs", "errorCode", "msgTitle", "msg")
    TARIFFS_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    tariffs: _containers.RepeatedCompositeFieldContainer[NowcaTariffPB]
    errorCode: int
    msgTitle: str
    msg: str
    def __init__(self, tariffs: _Optional[_Iterable[_Union[NowcaTariffPB, _Mapping]]] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class OrderPB(_message.Message):
    __slots__ = ("id", "orderId", "requestId", "userNumber", "payNumber", "amount", "authNumber", "authCode", "status", "createdAt", "errorCode", "card", "type", "msgTitle", "msg", "redirected", "href", "bankType", "redirectLink", "jetService")
    ID_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    REQUESTID_FIELD_NUMBER: _ClassVar[int]
    USERNUMBER_FIELD_NUMBER: _ClassVar[int]
    PAYNUMBER_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    CREATEDAT_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    REDIRECTED_FIELD_NUMBER: _ClassVar[int]
    HREF_FIELD_NUMBER: _ClassVar[int]
    BANKTYPE_FIELD_NUMBER: _ClassVar[int]
    REDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    JETSERVICE_FIELD_NUMBER: _ClassVar[int]
    id: int
    orderId: str
    requestId: str
    userNumber: str
    payNumber: str
    amount: int
    authNumber: str
    authCode: int
    status: str
    createdAt: str
    errorCode: int
    card: CardPB
    type: str
    msgTitle: str
    msg: str
    redirected: bool
    href: str
    bankType: str
    redirectLink: str
    jetService: str
    def __init__(self, id: _Optional[int] = ..., orderId: _Optional[str] = ..., requestId: _Optional[str] = ..., userNumber: _Optional[str] = ..., payNumber: _Optional[str] = ..., amount: _Optional[int] = ..., authNumber: _Optional[str] = ..., authCode: _Optional[int] = ..., status: _Optional[str] = ..., createdAt: _Optional[str] = ..., errorCode: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., type: _Optional[str] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., redirected: _Optional[bool] = ..., href: _Optional[str] = ..., bankType: _Optional[str] = ..., redirectLink: _Optional[str] = ..., jetService: _Optional[str] = ...) -> None: ...

class OrdersPB(_message.Message):
    __slots__ = ("orders", "paginate")
    ORDERS_FIELD_NUMBER: _ClassVar[int]
    PAGINATE_FIELD_NUMBER: _ClassVar[int]
    orders: _containers.RepeatedCompositeFieldContainer[OrderPB]
    paginate: Paginate
    def __init__(self, orders: _Optional[_Iterable[_Union[OrderPB, _Mapping]]] = ..., paginate: _Optional[_Union[Paginate, _Mapping]] = ...) -> None: ...

class Paginate(_message.Message):
    __slots__ = ("total", "perPage", "currentPage", "lastPage")
    TOTAL_FIELD_NUMBER: _ClassVar[int]
    PERPAGE_FIELD_NUMBER: _ClassVar[int]
    CURRENTPAGE_FIELD_NUMBER: _ClassVar[int]
    LASTPAGE_FIELD_NUMBER: _ClassVar[int]
    total: int
    perPage: int
    currentPage: int
    lastPage: int
    def __init__(self, total: _Optional[int] = ..., perPage: _Optional[int] = ..., currentPage: _Optional[int] = ..., lastPage: _Optional[int] = ...) -> None: ...

class SavedNumberPB(_message.Message):
    __slots__ = ("id", "name", "service", "number", "balance", "authCode", "needsBalance", "errorCode", "msgTitle", "msg")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    SERVICE_FIELD_NUMBER: _ClassVar[int]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    NEEDSBALANCE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    id: int
    name: str
    service: str
    number: str
    balance: str
    authCode: int
    needsBalance: bool
    errorCode: int
    msgTitle: str
    msg: str
    def __init__(self, id: _Optional[int] = ..., name: _Optional[str] = ..., service: _Optional[str] = ..., number: _Optional[str] = ..., balance: _Optional[str] = ..., authCode: _Optional[int] = ..., needsBalance: _Optional[bool] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class SavedNumbersPB(_message.Message):
    __slots__ = ("numbers",)
    NUMBERS_FIELD_NUMBER: _ClassVar[int]
    numbers: _containers.RepeatedCompositeFieldContainer[SavedNumberPB]
    def __init__(self, numbers: _Optional[_Iterable[_Union[SavedNumberPB, _Mapping]]] = ...) -> None: ...

class SazzOrderPB(_message.Message):
    __slots__ = ("phone", "planId", "card", "orderId", "authNumber", "authCode", "errorCode", "msgTitle", "msg", "redirected", "href", "redirectLink", "formUrl", "returnUrl")
    PHONE_FIELD_NUMBER: _ClassVar[int]
    PLANID_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    ORDERID_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    REDIRECTED_FIELD_NUMBER: _ClassVar[int]
    HREF_FIELD_NUMBER: _ClassVar[int]
    REDIRECTLINK_FIELD_NUMBER: _ClassVar[int]
    FORMURL_FIELD_NUMBER: _ClassVar[int]
    RETURNURL_FIELD_NUMBER: _ClassVar[int]
    phone: str
    planId: int
    card: CardPB
    orderId: int
    authNumber: str
    authCode: int
    errorCode: int
    msgTitle: str
    msg: str
    redirected: bool
    href: str
    redirectLink: str
    formUrl: str
    returnUrl: str
    def __init__(self, phone: _Optional[str] = ..., planId: _Optional[int] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., orderId: _Optional[int] = ..., authNumber: _Optional[str] = ..., authCode: _Optional[int] = ..., errorCode: _Optional[int] = ..., msgTitle: _Optional[str] = ..., msg: _Optional[str] = ..., redirected: _Optional[bool] = ..., href: _Optional[str] = ..., redirectLink: _Optional[str] = ..., formUrl: _Optional[str] = ..., returnUrl: _Optional[str] = ...) -> None: ...

class SazzPlanPB(_message.Message):
    __slots__ = ("id", "name", "price", "savingPercent", "durationDays", "description")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SAVINGPERCENT_FIELD_NUMBER: _ClassVar[int]
    DURATIONDAYS_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    id: int
    name: str
    price: int
    savingPercent: int
    durationDays: int
    description: str
    def __init__(self, id: _Optional[int] = ..., name: _Optional[str] = ..., price: _Optional[int] = ..., savingPercent: _Optional[int] = ..., durationDays: _Optional[int] = ..., description: _Optional[str] = ...) -> None: ...

class SazzPlansPB(_message.Message):
    __slots__ = ("plans",)
    PLANS_FIELD_NUMBER: _ClassVar[int]
    plans: _containers.RepeatedCompositeFieldContainer[SazzPlanPB]
    def __init__(self, plans: _Optional[_Iterable[_Union[SazzPlanPB, _Mapping]]] = ...) -> None: ...

class ServicePB(_message.Message):
    __slots__ = ("id", "type", "nameTk", "nameRu", "nameEn", "hintTk", "hintRu", "hintEn", "helperTk", "helperRu", "helperEn", "helperValue", "helperTitleTk", "helperTitleRu", "helperTitleEn", "helperDescTk", "helperDescRu", "helperDescEn", "warningTk", "warningRu", "warningEn", "commission")
    ID_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    NAMETK_FIELD_NUMBER: _ClassVar[int]
    NAMERU_FIELD_NUMBER: _ClassVar[int]
    NAMEEN_FIELD_NUMBER: _ClassVar[int]
    HINTTK_FIELD_NUMBER: _ClassVar[int]
    HINTRU_FIELD_NUMBER: _ClassVar[int]
    HINTEN_FIELD_NUMBER: _ClassVar[int]
    HELPERTK_FIELD_NUMBER: _ClassVar[int]
    HELPERRU_FIELD_NUMBER: _ClassVar[int]
    HELPEREN_FIELD_NUMBER: _ClassVar[int]
    HELPERVALUE_FIELD_NUMBER: _ClassVar[int]
    HELPERTITLETK_FIELD_NUMBER: _ClassVar[int]
    HELPERTITLERU_FIELD_NUMBER: _ClassVar[int]
    HELPERTITLEEN_FIELD_NUMBER: _ClassVar[int]
    HELPERDESCTK_FIELD_NUMBER: _ClassVar[int]
    HELPERDESCRU_FIELD_NUMBER: _ClassVar[int]
    HELPERDESCEN_FIELD_NUMBER: _ClassVar[int]
    WARNINGTK_FIELD_NUMBER: _ClassVar[int]
    WARNINGRU_FIELD_NUMBER: _ClassVar[int]
    WARNINGEN_FIELD_NUMBER: _ClassVar[int]
    COMMISSION_FIELD_NUMBER: _ClassVar[int]
    id: int
    type: str
    nameTk: str
    nameRu: str
    nameEn: str
    hintTk: str
    hintRu: str
    hintEn: str
    helperTk: str
    helperRu: str
    helperEn: str
    helperValue: str
    helperTitleTk: str
    helperTitleRu: str
    helperTitleEn: str
    helperDescTk: str
    helperDescRu: str
    helperDescEn: str
    warningTk: str
    warningRu: str
    warningEn: str
    commission: float
    def __init__(self, id: _Optional[int] = ..., type: _Optional[str] = ..., nameTk: _Optional[str] = ..., nameRu: _Optional[str] = ..., nameEn: _Optional[str] = ..., hintTk: _Optional[str] = ..., hintRu: _Optional[str] = ..., hintEn: _Optional[str] = ..., helperTk: _Optional[str] = ..., helperRu: _Optional[str] = ..., helperEn: _Optional[str] = ..., helperValue: _Optional[str] = ..., helperTitleTk: _Optional[str] = ..., helperTitleRu: _Optional[str] = ..., helperTitleEn: _Optional[str] = ..., helperDescTk: _Optional[str] = ..., helperDescRu: _Optional[str] = ..., helperDescEn: _Optional[str] = ..., warningTk: _Optional[str] = ..., warningRu: _Optional[str] = ..., warningEn: _Optional[str] = ..., commission: _Optional[float] = ...) -> None: ...

class ServicesPB(_message.Message):
    __slots__ = ("services", "additional", "halkbankCommission", "showQrTab", "contactPhones", "showCvcWarning", "showCvcForceWarning")
    SERVICES_FIELD_NUMBER: _ClassVar[int]
    ADDITIONAL_FIELD_NUMBER: _ClassVar[int]
    HALKBANKCOMMISSION_FIELD_NUMBER: _ClassVar[int]
    SHOWQRTAB_FIELD_NUMBER: _ClassVar[int]
    CONTACTPHONES_FIELD_NUMBER: _ClassVar[int]
    SHOWCVCWARNING_FIELD_NUMBER: _ClassVar[int]
    SHOWCVCFORCEWARNING_FIELD_NUMBER: _ClassVar[int]
    services: _containers.RepeatedCompositeFieldContainer[ServicePB]
    additional: _containers.RepeatedScalarFieldContainer[str]
    halkbankCommission: int
    showQrTab: bool
    contactPhones: _containers.RepeatedScalarFieldContainer[str]
    showCvcWarning: bool
    showCvcForceWarning: bool
    def __init__(self, services: _Optional[_Iterable[_Union[ServicePB, _Mapping]]] = ..., additional: _Optional[_Iterable[str]] = ..., halkbankCommission: _Optional[int] = ..., showQrTab: _Optional[bool] = ..., contactPhones: _Optional[_Iterable[str]] = ..., showCvcWarning: _Optional[bool] = ..., showCvcForceWarning: _Optional[bool] = ...) -> None: ...

class TutBannerPB(_message.Message):
    __slots__ = ("id", "url")
    ID_FIELD_NUMBER: _ClassVar[int]
    URL_FIELD_NUMBER: _ClassVar[int]
    id: int
    url: str
    def __init__(self, id: _Optional[int] = ..., url: _Optional[str] = ...) -> None: ...

class TutOrderPB(_message.Message):
    __slots__ = ("id", "contact", "secondaryContact", "quantity", "gallonQuantity", "region", "note", "paymentMethod", "card", "bankType", "createdAt", "status", "authNumber", "authCode", "waterPrice", "gallonPrice", "totalCost", "banners", "errorCode", "msgtitle", "msg")
    ID_FIELD_NUMBER: _ClassVar[int]
    CONTACT_FIELD_NUMBER: _ClassVar[int]
    SECONDARYCONTACT_FIELD_NUMBER: _ClassVar[int]
    QUANTITY_FIELD_NUMBER: _ClassVar[int]
    GALLONQUANTITY_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    NOTE_FIELD_NUMBER: _ClassVar[int]
    PAYMENTMETHOD_FIELD_NUMBER: _ClassVar[int]
    CARD_FIELD_NUMBER: _ClassVar[int]
    BANKTYPE_FIELD_NUMBER: _ClassVar[int]
    CREATEDAT_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    AUTHNUMBER_FIELD_NUMBER: _ClassVar[int]
    AUTHCODE_FIELD_NUMBER: _ClassVar[int]
    WATERPRICE_FIELD_NUMBER: _ClassVar[int]
    GALLONPRICE_FIELD_NUMBER: _ClassVar[int]
    TOTALCOST_FIELD_NUMBER: _ClassVar[int]
    BANNERS_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    id: int
    contact: str
    secondaryContact: str
    quantity: int
    gallonQuantity: int
    region: str
    note: str
    paymentMethod: str
    card: CardPB
    bankType: str
    createdAt: str
    status: str
    authNumber: str
    authCode: int
    waterPrice: int
    gallonPrice: int
    totalCost: int
    banners: _containers.RepeatedCompositeFieldContainer[TutBannerPB]
    errorCode: int
    msgtitle: str
    msg: str
    def __init__(self, id: _Optional[int] = ..., contact: _Optional[str] = ..., secondaryContact: _Optional[str] = ..., quantity: _Optional[int] = ..., gallonQuantity: _Optional[int] = ..., region: _Optional[str] = ..., note: _Optional[str] = ..., paymentMethod: _Optional[str] = ..., card: _Optional[_Union[CardPB, _Mapping]] = ..., bankType: _Optional[str] = ..., createdAt: _Optional[str] = ..., status: _Optional[str] = ..., authNumber: _Optional[str] = ..., authCode: _Optional[int] = ..., waterPrice: _Optional[int] = ..., gallonPrice: _Optional[int] = ..., totalCost: _Optional[int] = ..., banners: _Optional[_Iterable[_Union[TutBannerPB, _Mapping]]] = ..., errorCode: _Optional[int] = ..., msgtitle: _Optional[str] = ..., msg: _Optional[str] = ...) -> None: ...

class TutOrdersPB(_message.Message):
    __slots__ = ("orders", "paginate")
    ORDERS_FIELD_NUMBER: _ClassVar[int]
    PAGINATE_FIELD_NUMBER: _ClassVar[int]
    orders: _containers.RepeatedCompositeFieldContainer[TutOrderPB]
    paginate: Paginate
    def __init__(self, orders: _Optional[_Iterable[_Union[TutOrderPB, _Mapping]]] = ..., paginate: _Optional[_Union[Paginate, _Mapping]] = ...) -> None: ...

class UserPB(_message.Message):
    __slots__ = ("Phone", "Code", "Token", "Os", "OsVersion", "AppVersion", "RegistrationCooldown", "DeviceToken", "Locale", "ErrorCode", "MsgTitle", "Msg")
    PHONE_FIELD_NUMBER: _ClassVar[int]
    CODE_FIELD_NUMBER: _ClassVar[int]
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    OS_FIELD_NUMBER: _ClassVar[int]
    OSVERSION_FIELD_NUMBER: _ClassVar[int]
    APPVERSION_FIELD_NUMBER: _ClassVar[int]
    REGISTRATIONCOOLDOWN_FIELD_NUMBER: _ClassVar[int]
    DEVICETOKEN_FIELD_NUMBER: _ClassVar[int]
    LOCALE_FIELD_NUMBER: _ClassVar[int]
    ERRORCODE_FIELD_NUMBER: _ClassVar[int]
    MSGTITLE_FIELD_NUMBER: _ClassVar[int]
    MSG_FIELD_NUMBER: _ClassVar[int]
    Phone: str
    Code: str
    Token: str
    Os: str
    OsVersion: str
    AppVersion: str
    RegistrationCooldown: int
    DeviceToken: str
    Locale: str
    ErrorCode: int
    MsgTitle: str
    Msg: str
    def __init__(self, Phone: _Optional[str] = ..., Code: _Optional[str] = ..., Token: _Optional[str] = ..., Os: _Optional[str] = ..., OsVersion: _Optional[str] = ..., AppVersion: _Optional[str] = ..., RegistrationCooldown: _Optional[int] = ..., DeviceToken: _Optional[str] = ..., Locale: _Optional[str] = ..., ErrorCode: _Optional[int] = ..., MsgTitle: _Optional[str] = ..., Msg: _Optional[str] = ...) -> None: ...
