// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

interface IERC20 {
    function balanceOf(address account) external view returns (uint256);
    function transfer(address to, uint256 amount) external returns (bool);
}

interface IPair {
    function token0() external view returns (address);
    function getReserves() external view returns (uint112 reserve0, uint112 reserve1, uint32);
    function swap(uint256 amount0Out, uint256 amount1Out, address to, bytes calldata data) external;
}

/// @notice Injected with eth_call state override. Not a deployed contract.
contract BuySellProbe {
    function probe(address pair, address token, address weth, uint256 wethIn)
        external
        returns (uint256 buyBps, uint256 sellBps, bool honeypot)
    {
        (uint112 r0, uint112 r1,) = IPair(pair).getReserves();
        bool tokenIs0 = IPair(pair).token0() == token;
        uint256 reserveIn = tokenIs0 ? uint256(r1) : uint256(r0);
        uint256 reserveOut = tokenIs0 ? uint256(r0) : uint256(r1);
        uint256 quoted = _getAmountOut(wethIn, reserveIn, reserveOut);
        if (quoted == 0) {
            return (0, 0, false);
        }
        IERC20(weth).transfer(pair, wethIn);
        uint256 out0 = tokenIs0 ? quoted : 0;
        uint256 out1 = tokenIs0 ? 0 : quoted;
        IPair(pair).swap(out0, out1, address(this), "");
        uint256 got = IERC20(token).balanceOf(address(this));
        if (got == 0) {
            return (10000, 10000, true);
        }
        if (got < quoted) {
            buyBps = ((quoted - got) * 10000) / quoted;
        }
        uint256 pairBefore = IERC20(token).balanceOf(pair);
        try IERC20(token).transfer(pair, got) returns (bool ok) {
            if (!ok) {
                return (buyBps, 10000, true);
            }
        } catch {
            return (buyBps, 10000, true);
        }
        uint256 pairAfter = IERC20(token).balanceOf(pair);
        uint256 back = pairAfter > pairBefore ? pairAfter - pairBefore : 0;
        if (back == 0) {
            return (buyBps, 10000, true);
        }
        if (got > back) {
            sellBps = ((got - back) * 10000) / got;
        }
        honeypot = sellBps >= 9000 || buyBps >= 9000;
        return (buyBps, sellBps, honeypot);
    }

    function _getAmountOut(uint256 amountIn, uint256 reserveIn, uint256 reserveOut) internal pure returns (uint256) {
        if (amountIn == 0 || reserveIn == 0 || reserveOut == 0) return 0;
        uint256 amountInWithFee = amountIn * 997;
        return (amountInWithFee * reserveOut) / (reserveIn * 1000 + amountInWithFee);
    }
}
