// SPDX-License-Identifier: MIT
pragma solidity ^0.8.30;

/// @title Registro de contratos de Quilate (fase 2: probado, sin desplegar)
/// @notice Lleva el estado de cada compraventa de mineral: pactada, entregada y pagada. Cada paso exige las firmas de las
///         partes, de modo que ni Quilate ni una sola de ellas puede inventarlo, saltarlo o devolverlo.
/// @dev    Guarda huellas y estados; no guarda nombres, cantidades ni precios, no recibe dinero y no tiene dueño. El pago
///         va por Bre-B: la entidad aliada escucha el paso «Entregado» y gira en pesos.
///         Las partes firman fuera de la cadena (EIP-712) y cualquiera puede enviar la operación, así que el minero no
///         necesita billetera ni criptomonedas. Cada contrato usa claves nuevas: nadie puede seguir las ventas de alguien.
contract RegistroQuilate {
    enum Estado { SinRegistro, Pactado, Entregado, Pagado, EnDisputa }

    struct Ficha {
        address minero;
        Estado estado;
        Estado anterior;   // a dónde vuelve la venta cuando se resuelve una disputa
        uint16 pasos;      // cuántos pasos lleva: cada firma sirve para uno solo y no se puede reutilizar
        address comprador;
        uint64 fecha;
    }

    /// Por huella SHA-256 del contrato
    mapping(bytes32 => Ficha) public fichas;

    /// `soporte` es la huella del documento que respalda el paso: el acta de entrega, el comprobante o el reclamo
    event Paso(bytes32 indexed contrato, uint16 numero, Estado estado, bytes32 soporte);

    error PasoInvalido(Estado actual, Estado pedido);
    error FirmaInvalida();

    bytes32 private constant DOMINIO =
        keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)");
    bytes32 private constant PASO = keccak256("Paso(bytes32 contrato,uint16 numero,uint8 estado,bytes32 soporte)");
    uint256 private constant MITAD = 0x7FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF5D576E7357A4501DDFE92F46681B20A0;

    /// Las dos partes firmaron el contrato
    function pactar(
        bytes32 contrato, address minero, address comprador, bytes calldata firmaMinero, bytes calldata firmaComprador
    ) external {
        Ficha storage f = _desde(contrato, Estado.SinRegistro, Estado.Pactado);
        if (minero == comprador) revert FirmaInvalida();
        f.minero = minero;
        f.comprador = comprador;
        _losDos(f, contrato, Estado.Pactado, 0, firmaMinero, firmaComprador);
    }

    /// El comprador recibió el lote y los dos aceptaron el peso y la calidad
    function entregar(bytes32 contrato, bytes32 soporte, bytes calldata firmaMinero, bytes calldata firmaComprador) external {
        Ficha storage f = _desde(contrato, Estado.Pactado, Estado.Entregado);
        _losDos(f, contrato, Estado.Entregado, soporte, firmaMinero, firmaComprador);
    }

    /// El minero confirma que recibió el pago
    function pagar(bytes32 contrato, bytes32 soporte, bytes calldata firmaMinero) external {
        Ficha storage f = _desde(contrato, Estado.Entregado, Estado.Pagado);
        if (_firmante(f, contrato, Estado.Pagado, soporte, firmaMinero) != f.minero) revert FirmaInvalida();
        _anotar(f, contrato, Estado.Pagado, soporte);
    }

    /// Cualquiera de los dos puede detener la venta mientras no esté pagada
    function disputar(bytes32 contrato, bytes32 soporte, bytes calldata firma) external {
        Ficha storage f = fichas[contrato];
        if (f.estado != Estado.Pactado && f.estado != Estado.Entregado) revert PasoInvalido(f.estado, Estado.EnDisputa);
        address quien = _firmante(f, contrato, Estado.EnDisputa, soporte, firma);
        if (quien != f.minero && quien != f.comprador) revert FirmaInvalida();
        f.anterior = f.estado;
        _anotar(f, contrato, Estado.EnDisputa, soporte);
    }

    /// Con el acuerdo firmado por los dos, la venta sigue desde donde estaba
    function resolver(bytes32 contrato, bytes32 soporte, bytes calldata firmaMinero, bytes calldata firmaComprador) external {
        Ficha storage f = fichas[contrato];
        if (f.estado != Estado.EnDisputa) revert PasoInvalido(f.estado, f.anterior);
        _losDos(f, contrato, f.anterior, soporte, firmaMinero, firmaComprador);
    }

    function _desde(bytes32 contrato, Estado exigido, Estado pedido) private view returns (Ficha storage f) {
        f = fichas[contrato];
        if (f.estado != exigido) revert PasoInvalido(f.estado, pedido);
    }

    function _losDos(
        Ficha storage f, bytes32 contrato, Estado estado, bytes32 soporte, bytes calldata firmaMinero, bytes calldata firmaComprador
    ) private {
        if (_firmante(f, contrato, estado, soporte, firmaMinero) != f.minero) revert FirmaInvalida();
        if (_firmante(f, contrato, estado, soporte, firmaComprador) != f.comprador) revert FirmaInvalida();
        _anotar(f, contrato, estado, soporte);
    }

    function _anotar(Ficha storage f, bytes32 contrato, Estado estado, bytes32 soporte) private {
        f.estado = estado;
        f.pasos += 1;
        f.fecha = uint64(block.timestamp);
        emit Paso(contrato, f.pasos, estado, soporte);
    }

    /// Quién firmó el paso que sigue. La firma queda atada a esta red, a este registro y al número del paso.
    function _firmante(Ficha storage f, bytes32 contrato, Estado estado, bytes32 soporte, bytes calldata firma)
        private view returns (address quien)
    {
        if (firma.length != 65) revert FirmaInvalida();
        bytes32 dominio = keccak256(abi.encode(DOMINIO, keccak256("Quilate"), keccak256("1"), block.chainid, address(this)));
        bytes32 paso = keccak256(abi.encode(PASO, contrato, f.pasos + 1, uint8(estado), soporte));
        bytes32 s = bytes32(firma[32:64]);
        if (uint256(s) > MITAD) revert FirmaInvalida();  // una misma firma tiene dos formas; solo se acepta una
        quien = ecrecover(keccak256(abi.encodePacked("\x19\x01", dominio, paso)), uint8(firma[64]), bytes32(firma[0:32]), s);
        if (quien == address(0)) revert FirmaInvalida();
    }
}
