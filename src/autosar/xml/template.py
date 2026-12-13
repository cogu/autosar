"""
Template classes and helpers for declarative AUTOSAR XML modeling.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
import copy
from dataclasses import dataclass
from typing import Any, Generic, TYPE_CHECKING, TypeVar, overload
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum

if TYPE_CHECKING:
    from autosar.xml.workspace import Workspace

DEFAULT_NAMESPACE = "Default"

_ElementT = TypeVar("_ElementT", bound=ar_element.ARElement)
_ElementT_co = TypeVar("_ElementT_co", bound=ar_element.ARElement, covariant=True)
_ResultT_co = TypeVar("_ResultT_co", covariant=True)
_SwcT = TypeVar("_SwcT", bound=ar_element.SwComponentType)


class TemplateBase(ABC):
    """
    Base class for all templates.
    """


class GenericTemplate(TemplateBase, Generic[_ResultT_co]):
    """
    Generic template class.

    Gives full flexibility to the caller; the workspace invokes :meth:`apply`
    directly without managing packages or idempotency.
    """

    @abstractmethod
    def apply(self, workspace: Workspace, **kwargs: Any) -> _ResultT_co:
        """
        Apply this template to the workspace.
        """


class ElementTemplate(TemplateBase, Generic[_ElementT_co]):
    """
    Generic template class for AUTOSAR :class:`~autosar.xml.element.ARElement`
    objects.

    Requires that ``namespace_name`` (default ``"Default"``) has been
    configured in the workspace before applying the template.
    """

    def __init__(
        self,
        element_name: str,
        package_role: ar_enum.PackageRole | str,
        namespace_name: str = DEFAULT_NAMESPACE,
        depends: Sequence[TemplateBase] | None = None,
    ) -> None:
        self.element_name = element_name
        self.package_role = package_role
        self.namespace_name = namespace_name
        self.depends = depends

    @abstractmethod
    def create(self, workspace: Workspace) -> _ElementT_co:
        """
        Element creation method.

        When invoked via :meth:`Workspace.apply`, the workspace automatically:

        * Applies any optional ``depends`` templates beforehand
        * Ensures the target package for ``(namespace_name, package_role)`` exists
        * Returns the existing element if one with ``element_name`` already exists
        * Appends the newly created element to the target package

        Dependencies should normally be resolved on demand inside ``create``
        by calling ``workspace.apply(dep_template)``.
        """

    def apply_to_package(
        self,
        package: ar_element.Package,
        workspace: Workspace,
    ) -> _ElementT_co:
        """
        Create the element and append it to ``package``.

        Called by :meth:`Workspace.apply` when ``element_name`` does not yet
        exist in ``package``. Subclasses that need the element attached to
        ``package`` before populating its children (such as
        :class:`SwComponentTemplate`) override this method.
        """
        elem = self.create(workspace)
        if elem is None:
            raise TypeError(f"{self.element_name}: create() did not return an element")
        if not isinstance(elem, ar_element.ARElement):
            raise TypeError(f"{str(type(elem))}: Class is not an ARElement")
        package.append(elem)
        return elem

    def package(self, workspace: Workspace) -> ar_element.Package:
        """
        Return (creating if needed) the target package for this template.
        """
        package_ref = workspace.get_package_ref_by_role(self.namespace_name, self.package_role)
        return workspace.make_packages(package_ref)

    def ref(self, workspace: Workspace) -> str:
        """
        Reference the element will have once created.
        """
        package_ref = workspace.get_package_ref_by_role(self.namespace_name, self.package_role)
        return package_ref + "/" + self.element_name


class _FunctionElementTemplate(ElementTemplate[_ElementT]):
    """ElementTemplate backed by a factory callable."""

    def __init__(
        self,
        element_name: str,
        package_role: ar_enum.PackageRole | str,
        create_func: Callable[[Workspace], _ElementT],
        namespace_name: str = DEFAULT_NAMESPACE,
        depends: Sequence[TemplateBase] | None = None,
    ) -> None:
        super().__init__(
            element_name,
            package_role,
            namespace_name=namespace_name,
            depends=depends,
        )
        self._create_func = create_func

    def create(self, workspace: Workspace) -> _ElementT:
        return self._create_func(workspace)


def element_template(
    package_role: ar_enum.PackageRole | str,
    *,
    name: str | None = None,
    namespace_name: str = DEFAULT_NAMESPACE,
    depends: Sequence[TemplateBase] | None = None,
) -> Callable[[Callable[[Workspace], _ElementT]], ElementTemplate[_ElementT]]:
    """
    Decorator converting a function ``(workspace) -> ARElement`` into an
    :class:`ElementTemplate`.

    By default ``element_name`` is taken from the decorated function's
    ``__name__`` unless ``name`` is specified explicitly.
    """
    def decorator(func: Callable[[Workspace], _ElementT]) -> ElementTemplate[_ElementT]:
        elem_name = func.__name__ if name is None else name
        return _FunctionElementTemplate(
            elem_name,
            package_role,
            func,
            namespace_name=namespace_name,
            depends=depends,
        )

    return decorator


@dataclass(frozen=True)
class PortApiOptions:
    """
    Declarative ``PortApiOption`` settings attached to a :class:`PortEndpoint`
    and applied automatically to the component's ``SwcInternalBehavior`` by
    :class:`SwComponentTemplate`.
    """

    enable_take_address: bool | None = None
    indirect_api: bool | None = None
    error_handling: ar_enum.DataTransformationErrorHandling | None = None
    port_arg_values: ar_element.PortDefinedArgumentValueArgType = None
    supported_features: ar_element.SwcSupportedFeatureArgType = None
    transformer_status_forwarding: ar_enum.DataTransformationStatusForwarding | None = None

    def is_empty(self) -> bool:
        """Return True if no option field is set."""
        return (
            self.enable_take_address is None
            and self.indirect_api is None
            and self.error_handling is None
            and self.port_arg_values is None
            and self.supported_features is None
            and self.transformer_status_forwarding is None
        )

    def merge(self, **overrides: Any) -> PortApiOptions:
        """Return a new :class:`PortApiOptions` with non-None override fields applied."""
        return PortApiOptions(
            enable_take_address=(
                self.enable_take_address
                if overrides.get("enable_take_address") is None
                else overrides["enable_take_address"]
            ),
            indirect_api=(
                self.indirect_api
                if overrides.get("indirect_api") is None
                else overrides["indirect_api"]
            ),
            error_handling=(
                self.error_handling
                if overrides.get("error_handling") is None
                else overrides["error_handling"]
            ),
            port_arg_values=(
                self.port_arg_values
                if overrides.get("port_arg_values") is None
                else overrides["port_arg_values"]
            ),
            supported_features=(
                self.supported_features
                if overrides.get("supported_features") is None
                else overrides["supported_features"]
            ),
            transformer_status_forwarding=(
                self.transformer_status_forwarding
                if overrides.get("transformer_status_forwarding") is None
                else overrides["transformer_status_forwarding"]
            ),
        )


def _merge_api_options(
    existing: PortApiOptions | None,
    api_options: PortApiOptions | None,
    *,
    enable_take_address: bool | None = None,
    indirect_api: bool | None = None,
    error_handling: ar_enum.DataTransformationErrorHandling | None = None,
    port_arg_values: ar_element.PortDefinedArgumentValueArgType = None,
    supported_features: ar_element.SwcSupportedFeatureArgType = None,
    transformer_status_forwarding: ar_enum.DataTransformationStatusForwarding | None = None,
) -> PortApiOptions | None:
    """Combine existing PortApiOptions, an explicit PortApiOptions object, and keyword overrides."""
    base = existing if api_options is None else api_options
    overrides = {
        "enable_take_address": enable_take_address,
        "indirect_api": indirect_api,
        "error_handling": error_handling,
        "port_arg_values": port_arg_values,
        "supported_features": supported_features,
        "transformer_status_forwarding": transformer_status_forwarding,
    }
    has_override = any(value is not None for value in overrides.values())
    if base is None and not has_override:
        return None
    merged = (PortApiOptions() if base is None else base).merge(**overrides)
    return None if merged.is_empty() else merged


class PortEndpoint(ABC):
    """
    Bound directional port descriptor (provide/send or require/receive).

    Can be applied directly via :meth:`apply` or collected in a ``ports``
    sequence passed to :class:`SwComponentTemplate`, :func:`swc_template`,
    or :func:`apply_ports`.
    """

    def __init__(
        self,
        port_template: PortTemplate,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        api_options: PortApiOptions | None = None,
    ) -> None:
        self.port_template = port_template
        self.name = name
        self.com_spec = copy.deepcopy(com_spec) if com_spec is not None else None
        self.replace_com_spec = replace_com_spec
        self.api_options = api_options

    @abstractmethod
    def apply(
        self,
        swc: ar_element.SwComponentType,
        workspace: Workspace | None = None,
    ) -> ar_element.PortPrototype:
        """Create the port on ``swc``."""


class ProvidePortEndpoint(PortEndpoint):
    """Bound provide/send port descriptor."""

    def apply(
        self,
        swc: ar_element.SwComponentType,
        workspace: Workspace | None = None,
    ) -> ar_element.ProvidePortPrototype:
        """Create a provide port on ``swc``."""
        return self.port_template.provide(
            swc,
            workspace,
            name=self.name,
            com_spec=self.com_spec,
            replace_com_spec=self.replace_com_spec,
        )

    def with_options(
        self,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        api_options: PortApiOptions | None = None,
        enable_take_address: bool | None = None,
        indirect_api: bool | None = None,
        error_handling: ar_enum.DataTransformationErrorHandling | None = None,
        port_arg_values: ar_element.PortDefinedArgumentValueArgType = None,
        supported_features: ar_element.SwcSupportedFeatureArgType = None,
        transformer_status_forwarding: ar_enum.DataTransformationStatusForwarding | None = None,
    ) -> ProvidePortEndpoint:
        """Return a new provide-port endpoint with overridden port or API options."""
        merged_api = _merge_api_options(
            self.api_options,
            api_options,
            enable_take_address=enable_take_address,
            indirect_api=indirect_api,
            error_handling=error_handling,
            port_arg_values=port_arg_values,
            supported_features=supported_features,
            transformer_status_forwarding=transformer_status_forwarding,
        )
        return ProvidePortEndpoint(
            self.port_template,
            name=self.name if name is None else name,
            com_spec=self.com_spec if com_spec is None else com_spec,
            replace_com_spec=replace_com_spec or self.replace_com_spec,
            api_options=merged_api,
        )


class RequirePortEndpoint(PortEndpoint):
    """Bound require/receive port descriptor."""

    def __init__(
        self,
        port_template: PortTemplate,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        allow_unconnected: bool | None = None,
        api_options: PortApiOptions | None = None,
    ) -> None:
        super().__init__(
            port_template,
            name=name,
            com_spec=com_spec,
            replace_com_spec=replace_com_spec,
            api_options=api_options,
        )
        self.allow_unconnected = allow_unconnected

    def apply(
        self,
        swc: ar_element.SwComponentType,
        workspace: Workspace | None = None,
    ) -> ar_element.RequirePortPrototype:
        """Create a require port on ``swc``."""
        return self.port_template.require(
            swc,
            workspace,
            name=self.name,
            com_spec=self.com_spec,
            replace_com_spec=self.replace_com_spec,
            allow_unconnected=self.allow_unconnected,
        )

    def with_options(
        self,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        allow_unconnected: bool | None = None,
        api_options: PortApiOptions | None = None,
        enable_take_address: bool | None = None,
        indirect_api: bool | None = None,
        error_handling: ar_enum.DataTransformationErrorHandling | None = None,
        port_arg_values: ar_element.PortDefinedArgumentValueArgType = None,
        supported_features: ar_element.SwcSupportedFeatureArgType = None,
        transformer_status_forwarding: ar_enum.DataTransformationStatusForwarding | None = None,
    ) -> RequirePortEndpoint:
        """Return a new require-port endpoint with overridden port or API options."""
        merged_api = _merge_api_options(
            self.api_options,
            api_options,
            enable_take_address=enable_take_address,
            indirect_api=indirect_api,
            error_handling=error_handling,
            port_arg_values=port_arg_values,
            supported_features=supported_features,
            transformer_status_forwarding=transformer_status_forwarding,
        )
        return RequirePortEndpoint(
            self.port_template,
            name=self.name if name is None else name,
            com_spec=self.com_spec if com_spec is None else com_spec,
            replace_com_spec=replace_com_spec or self.replace_com_spec,
            allow_unconnected=(
                self.allow_unconnected if allow_unconnected is None else allow_unconnected
            ),
            api_options=merged_api,
        )


class PortTemplate:
    """
    Reusable port definition bundling a default port name, port interface
    template, optional init value, and default provide/require ``com_spec``
    options.

    Use :meth:`provide` / :meth:`require` directly inside a component template,
    or pass the :attr:`Provide` / :attr:`Require` endpoints to
    :class:`SwComponentTemplate`, :func:`swc_template`, or :func:`apply_ports`.
    """

    def __init__(
        self,
        name: str,
        port_interface: ElementTemplate[ar_element.PortInterface],
        init_value: ElementTemplate[ar_element.ConstantSpecification] | Any = None,
        *,
        provide_com_spec: dict[str, Any] | None = None,
        require_com_spec: dict[str, Any] | None = None,
        allow_unconnected: bool | None = None,
    ) -> None:
        self.name = name
        self.port_interface = port_interface
        self.init_value = init_value
        self.provide_com_spec = (
            copy.deepcopy(provide_com_spec) if provide_com_spec is not None else None
        )
        self.require_com_spec = (
            copy.deepcopy(require_com_spec) if require_com_spec is not None else None
        )
        self.allow_unconnected = allow_unconnected

    @property
    def Provide(self) -> ProvidePortEndpoint:  # pylint: disable=invalid-name
        """Bound provide-port endpoint for declarative port lists."""
        return ProvidePortEndpoint(self)

    @property
    def Require(self) -> RequirePortEndpoint:  # pylint: disable=invalid-name
        """Bound require-port endpoint for declarative port lists."""
        return RequirePortEndpoint(self)

    def provide(
        self,
        swc: ar_element.SwComponentType,
        workspace: Workspace | None = None,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        **kwargs: Any,
    ) -> ar_element.ProvidePortPrototype:
        """Create a provide port on ``swc``, auto-applying its interface and init constant."""
        ws = self._resolve_workspace(swc, workspace)
        port_if = ws.apply(self.port_interface)
        resolved_com_spec = self._build_com_spec(
            ws, self.provide_com_spec, com_spec, replace_com_spec
        )
        return swc.create_provide_port(
            self.name if name is None else name,
            port_if,
            com_spec=resolved_com_spec,
            **kwargs,
        )

    def require(
        self,
        swc: ar_element.SwComponentType,
        workspace: Workspace | None = None,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        allow_unconnected: bool | None = None,
        **kwargs: Any,
    ) -> ar_element.RequirePortPrototype:
        """Create a require port on ``swc``, auto-applying its interface and init constant."""
        ws = self._resolve_workspace(swc, workspace)
        port_if = ws.apply(self.port_interface)
        resolved_com_spec = self._build_com_spec(
            ws, self.require_com_spec, com_spec, replace_com_spec
        )
        resolved_allow = self.allow_unconnected if allow_unconnected is None else allow_unconnected
        return swc.create_require_port(
            self.name if name is None else name,
            port_if,
            com_spec=resolved_com_spec,
            allow_unconnected=resolved_allow,
            **kwargs,
        )

    @staticmethod
    def _resolve_workspace(
        swc: ar_element.SwComponentType,
        workspace: Workspace | None,
    ) -> Workspace:
        if workspace is not None:
            return workspace
        from autosar.xml.workspace import Workspace as _Workspace  # pylint: disable=import-outside-toplevel
        root = swc.root_collection()
        if isinstance(root, _Workspace):
            return root
        raise RuntimeError(
            f"Component '{swc.name}' is not attached to a Workspace; pass workspace explicitly"
        )

    def _build_com_spec(
        self,
        workspace: Workspace,
        default_com_spec: dict[str, Any] | None,
        override_com_spec: dict[str, Any] | None,
        replace_com_spec: bool,
    ) -> dict[str, Any] | None:
        merged: dict[str, Any] = {}
        if not replace_com_spec and default_com_spec is not None:
            merged = copy.deepcopy(default_com_spec)
        if override_com_spec is not None:
            for key, value in override_com_spec.items():
                if value is None:
                    merged.pop(key, None)
                else:
                    merged[key] = copy.deepcopy(value)
        if self.init_value is not None and "init_value" not in merged:
            if override_com_spec is None or "init_value" not in override_com_spec:
                merged["init_value"] = self.init_value
        if "init_value" in merged and isinstance(merged["init_value"], ElementTemplate):
            const_elem = workspace.apply(merged["init_value"])
            if not isinstance(const_elem, ar_element.ConstantSpecification):
                raise TypeError(
                    f"init_value template must produce a ConstantSpecification, got {type(const_elem)}"
                )
            merged["init_value"] = const_elem.ref()
        return merged if merged else None


class SignalTemplate(PortTemplate):
    """
    Specialized :class:`PortTemplate` for Sender/Receiver ports.

    Exposes :meth:`send` / :meth:`receive` methods and :attr:`Send` /
    :attr:`Receive` endpoints alongside convenient keyword arguments for
    common receiver communication-specification defaults.
    """

    def __init__(
        self,
        name: str,
        port_interface: ElementTemplate[ar_element.SenderReceiverInterface],
        init_value: ElementTemplate[ar_element.ConstantSpecification] | Any = None,
        *,
        alive_timeout: int | float | None = None,
        enable_update: bool | None = None,
        uses_end_to_end_protection: bool | None = None,
        handle_never_received: bool | None = None,
        queue_length: int | None = None,
        provide_com_spec: dict[str, Any] | None = None,
        require_com_spec: dict[str, Any] | None = None,
        allow_unconnected: bool | None = None,
    ) -> None:
        merged_require: dict[str, Any] = {}
        if alive_timeout is not None:
            merged_require["alive_timeout"] = alive_timeout
        if enable_update is not None:
            merged_require["enable_update"] = enable_update
        if uses_end_to_end_protection is not None:
            merged_require["uses_end_to_end_protection"] = uses_end_to_end_protection
        if handle_never_received is not None:
            merged_require["handle_never_received"] = handle_never_received
        if queue_length is not None:
            merged_require["queue_length"] = queue_length
        if require_com_spec is not None:
            merged_require.update(require_com_spec)
        super().__init__(
            name,
            port_interface,
            init_value,
            provide_com_spec=provide_com_spec,
            require_com_spec=merged_require if merged_require else None,
            allow_unconnected=allow_unconnected,
        )

    @property
    def Send(self) -> ProvidePortEndpoint:  # pylint: disable=invalid-name
        """Alias for :attr:`Provide`."""
        return self.Provide

    @property
    def Receive(self) -> RequirePortEndpoint:  # pylint: disable=invalid-name
        """Alias for :attr:`Require`."""
        return self.Require

    def send(
        self,
        swc: ar_element.SwComponentType,
        workspace: Workspace | None = None,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        **kwargs: Any,
    ) -> ar_element.ProvidePortPrototype:
        """Alias for :meth:`provide`."""
        return self.provide(
            swc,
            workspace,
            name=name,
            com_spec=com_spec,
            replace_com_spec=replace_com_spec,
            **kwargs,
        )

    def receive(
        self,
        swc: ar_element.SwComponentType,
        workspace: Workspace | None = None,
        *,
        name: str | None = None,
        com_spec: dict[str, Any] | None = None,
        replace_com_spec: bool = False,
        allow_unconnected: bool | None = None,
        **kwargs: Any,
    ) -> ar_element.RequirePortPrototype:
        """Alias for :meth:`require`."""
        return self.require(
            swc,
            workspace,
            name=name,
            com_spec=com_spec,
            replace_com_spec=replace_com_spec,
            allow_unconnected=allow_unconnected,
            **kwargs,
        )


def apply_ports(
    swc: ar_element.SwComponentType,
    ports: Sequence[PortEndpoint],
    workspace: Workspace | None = None,
) -> list[ar_element.PortPrototype]:
    """Apply a sequence of :class:`PortEndpoint` descriptors to ``swc``."""
    return [port.apply(swc, workspace) for port in ports]


class SwComponentTemplate(ElementTemplate[_SwcT]):
    """
    Base template for AUTOSAR software component types.

    Automatically creates the component instance and appends it to its target
    package *before* applying any declarative ``ports`` and invoking
    :meth:`populate`, so port creation, internal behavior builders, and
    connector helpers can resolve references and locate the workspace
    immediately. If population fails, the partially created component is
    removed from the package.
    """

    def __init__(
        self,
        element_name: str,
        component_class: type[_SwcT],
        namespace_name: str = DEFAULT_NAMESPACE,
        depends: Sequence[TemplateBase] | None = None,
        ports: Sequence[PortEndpoint] | None = None,
    ) -> None:
        super().__init__(
            element_name,
            ar_enum.PackageRole.COMPONENT_TYPE,
            namespace_name=namespace_name,
            depends=depends,
        )
        self.component_class = component_class
        self.ports = tuple(ports) if ports is not None else ()

    def create(self, workspace: Workspace) -> _SwcT:
        """Construct the empty software component element."""
        return self.component_class(self.element_name)

    def populate(self, swc: _SwcT, workspace: Workspace) -> None:
        """Populate ports, internal behavior, prototypes, or connectors on ``swc``."""

    def apply_to_package(
        self,
        package: ar_element.Package,
        workspace: Workspace,
    ) -> _SwcT:
        swc = self.create(workspace)
        package.append(swc)
        try:
            port_api_entries: list[tuple[str, PortApiOptions]] = []
            for port_endpoint in self.ports:
                port = port_endpoint.apply(swc, workspace)
                if port_endpoint.api_options is not None and not port_endpoint.api_options.is_empty():
                    port_api_entries.append((port.name, port_endpoint.api_options))
            self.populate(swc, workspace)
            if port_api_entries:
                self._apply_port_api_options(swc, port_api_entries)
        except Exception:
            package.remove(swc)
            raise
        return swc

    @staticmethod
    def _apply_port_api_options(
        swc: ar_element.SwComponentType,
        entries: list[tuple[str, PortApiOptions]],
    ) -> None:
        if not isinstance(swc, ar_element.AtomicSoftwareComponentType):
            raise TypeError(
                f"Component '{swc.name}' is not an AtomicSoftwareComponentType and cannot have PortApiOptions"
            )
        behavior = swc.internal_behavior
        if behavior is None:
            behavior = swc.create_internal_behavior()
        for port_name, opts in entries:
            behavior.create_port_api_options(
                port_name,
                enable_take_address=opts.enable_take_address,
                indirect_api=opts.indirect_api,
                error_handling=opts.error_handling,
                port_arg_values=opts.port_arg_values,
                supported_features=opts.supported_features,
                transformer_status_forwarding=opts.transformer_status_forwarding,
            )


class ApplicationSwcTemplate(SwComponentTemplate[ar_element.ApplicationSoftwareComponentType]):
    """Template base class for :class:`~autosar.xml.element.ApplicationSoftwareComponentType`."""

    def __init__(
        self,
        element_name: str,
        namespace_name: str = DEFAULT_NAMESPACE,
        depends: Sequence[TemplateBase] | None = None,
        ports: Sequence[PortEndpoint] | None = None,
    ) -> None:
        super().__init__(
            element_name,
            ar_element.ApplicationSoftwareComponentType,
            namespace_name=namespace_name,
            depends=depends,
            ports=ports,
        )


class CompositionSwcTemplate(SwComponentTemplate[ar_element.CompositionSwComponentType]):
    """Template base class for :class:`~autosar.xml.element.CompositionSwComponentType`."""

    def __init__(
        self,
        element_name: str,
        namespace_name: str = DEFAULT_NAMESPACE,
        depends: Sequence[TemplateBase] | None = None,
        ports: Sequence[PortEndpoint] | None = None,
    ) -> None:
        super().__init__(
            element_name,
            ar_element.CompositionSwComponentType,
            namespace_name=namespace_name,
            depends=depends,
            ports=ports,
        )


class _FunctionSwComponentTemplate(SwComponentTemplate[_SwcT]):
    """SwComponentTemplate backed by a populate callable."""

    def __init__(
        self,
        element_name: str,
        component_class: type[_SwcT],
        populate_func: Callable[[_SwcT, Workspace], None],
        namespace_name: str = DEFAULT_NAMESPACE,
        depends: Sequence[TemplateBase] | None = None,
        ports: Sequence[PortEndpoint] | None = None,
    ) -> None:
        super().__init__(
            element_name,
            component_class,
            namespace_name=namespace_name,
            depends=depends,
            ports=ports,
        )
        self._populate_func = populate_func

    def populate(self, swc: _SwcT, workspace: Workspace) -> None:
        self._populate_func(swc, workspace)


@overload
def swc_template(
    func: Callable[[ar_element.ApplicationSoftwareComponentType, Workspace], None],
) -> SwComponentTemplate[ar_element.ApplicationSoftwareComponentType]:
    ...


@overload
def swc_template(
    func: None = None,
    *,
    component_class: type[_SwcT],
    name: str | None = None,
    namespace_name: str = DEFAULT_NAMESPACE,
    depends: Sequence[TemplateBase] | None = None,
    ports: Sequence[PortEndpoint] | None = None,
) -> Callable[[Callable[[_SwcT, Workspace], None]], SwComponentTemplate[_SwcT]]:
    ...


@overload
def swc_template(
    func: None = None,
    *,
    name: str | None = None,
    namespace_name: str = DEFAULT_NAMESPACE,
    depends: Sequence[TemplateBase] | None = None,
    ports: Sequence[PortEndpoint] | None = None,
) -> Callable[
    [Callable[[ar_element.ApplicationSoftwareComponentType, Workspace], None]],
    SwComponentTemplate[ar_element.ApplicationSoftwareComponentType],
]:
    ...


def swc_template(
    func: Callable[..., None] | None = None,
    *,
    component_class: type[ar_element.SwComponentType] = ar_element.ApplicationSoftwareComponentType,
    name: str | None = None,
    namespace_name: str = DEFAULT_NAMESPACE,
    depends: Sequence[TemplateBase] | None = None,
    ports: Sequence[PortEndpoint] | None = None,
) -> Any:
    """
    Decorator converting a populate function ``(swc, workspace) -> None``
    into a :class:`SwComponentTemplate`.

    Defaults to :class:`~autosar.xml.element.ApplicationSoftwareComponentType`
    and uses the function name as ``element_name`` unless ``name`` is given.
    """
    def decorator(populate_func: Callable[..., None]) -> SwComponentTemplate[Any]:
        elem_name = populate_func.__name__ if name is None else name
        return _FunctionSwComponentTemplate(
            elem_name,
            component_class,
            populate_func,
            namespace_name=namespace_name,
            depends=depends,
            ports=ports,
        )

    if func is not None:
        return decorator(func)
    return decorator


@overload
def composition_swc_template(
    func: Callable[[ar_element.CompositionSwComponentType, Workspace], None],
) -> SwComponentTemplate[ar_element.CompositionSwComponentType]:
    ...


@overload
def composition_swc_template(
    func: None = None,
    *,
    name: str | None = None,
    namespace_name: str = DEFAULT_NAMESPACE,
    depends: Sequence[TemplateBase] | None = None,
    ports: Sequence[PortEndpoint] | None = None,
) -> Callable[
    [Callable[[ar_element.CompositionSwComponentType, Workspace], None]],
    SwComponentTemplate[ar_element.CompositionSwComponentType],
]:
    ...


def composition_swc_template(
    func: Callable[[ar_element.CompositionSwComponentType, Workspace], None] | None = None,
    *,
    name: str | None = None,
    namespace_name: str = DEFAULT_NAMESPACE,
    depends: Sequence[TemplateBase] | None = None,
    ports: Sequence[PortEndpoint] | None = None,
) -> Any:
    """
    Decorator converting a populate function ``(swc, workspace) -> None``
    into a :class:`SwComponentTemplate` for
    :class:`~autosar.xml.element.CompositionSwComponentType`.
    """
    return swc_template(
        func,  # type: ignore[call-overload]
        component_class=ar_element.CompositionSwComponentType,
        name=name,
        namespace_name=namespace_name,
        depends=depends,
        ports=ports,
    )
