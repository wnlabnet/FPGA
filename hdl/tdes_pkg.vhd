-- Triple DES (EDE) の演算部品をまとめたパッケージ
-- ビット番号は FIPS 46-3 に従い、DES のビット 1 を最上位ビットとする。
library ieee;
use ieee.std_logic_1164.all;

package tdes_pkg is
  subtype block_t  is std_logic_vector(63 downto 0);
  subtype subkey_t is std_logic_vector(47 downto 0);
  type subkeys_t is array (1 to 48) of subkey_t;

  function initial_perm(x : block_t) return block_t;
  function final_perm(x : block_t) return block_t;
  -- 1 ラウンド分の組み合わせ回路。no_swap は各 DES の最終ラウンド（16, 32, 48）
  function round_fn(lr : block_t; k : subkey_t; no_swap : boolean) return block_t;
  -- key = K1 & K2 & K3 から 48 個のサブ鍵を作る（置換と回転だけなので配線になる）
  function tdes_subkeys(key : std_logic_vector(191 downto 0)) return subkeys_t;
end package;

package body tdes_pkg is
  type perm_t is array (natural range <>) of positive;

  constant IP_T : perm_t := (
    58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7);
  constant FP_T : perm_t := (
    40, 8, 48, 16, 56, 24, 64, 32, 39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30, 37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28, 35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26, 33, 1, 41, 9, 49, 17, 57, 25);
  constant E_T : perm_t := (
    32, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9, 8, 9, 10, 11,
    12, 13, 12, 13, 14, 15, 16, 17, 16, 17, 18, 19, 20, 21, 20, 21,
    22, 23, 24, 25, 24, 25, 26, 27, 28, 29, 28, 29, 30, 31, 32, 1);
  constant P_T : perm_t := (
    16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25);
  constant PC1_T : perm_t := (
    57, 49, 41, 33, 25, 17, 9, 1, 58, 50, 42, 34, 26, 18,
    10, 2, 59, 51, 43, 35, 27, 19, 11, 3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15, 7, 62, 54, 46, 38, 30, 22,
    14, 6, 61, 53, 45, 37, 29, 21, 13, 5, 28, 20, 12, 4);
  constant PC2_T : perm_t := (
    14, 17, 11, 24, 1, 5, 3, 28, 15, 6, 21, 10,
    23, 19, 12, 4, 26, 8, 16, 7, 27, 20, 13, 2,
    41, 52, 31, 37, 47, 55, 30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53, 46, 42, 50, 36, 29, 32);
  type shifts_t is array (1 to 16) of natural;
  constant SHIFTS : shifts_t := (1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1);

  type sbox_t is array (0 to 3, 0 to 15) of natural range 0 to 15;
  type sboxes_t is array (1 to 8) of sbox_t;
  constant SBOX : sboxes_t := (
    ((14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7),
     (0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8),
     (4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0),
     (15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13)),
    ((15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10),
     (3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5),
     (0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15),
     (13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9)),
    ((10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8),
     (13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1),
     (13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7),
     (1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12)),
    ((7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15),
     (13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9),
     (10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4),
     (3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14)),
    ((2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9),
     (14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6),
     (4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14),
     (11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3)),
    ((12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11),
     (10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8),
     (9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6),
     (4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13)),
    ((4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1),
     (13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6),
     (1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2),
     (6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12)),
    ((13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7),
     (1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2),
     (7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8),
     (2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11)));

  -- 表 t に従ってビットを並べ替える（DES のビット p は x(x'length - p)）
  function permute(x : std_logic_vector; t : perm_t) return std_logic_vector is
    constant n  : natural := x'length;
    variable xn : std_logic_vector(n - 1 downto 0) := x;
    variable y  : std_logic_vector(t'length - 1 downto 0);
  begin
    for j in 0 to t'length - 1 loop
      y(t'length - 1 - j) := xn(n - t(t'low + j));
    end loop;
    return y;
  end function;

  function to_nat(v : std_logic_vector) return natural is
    variable r : natural := 0;
  begin
    for i in v'range loop
      r := r * 2;
      if v(i) = '1' then r := r + 1; end if;
    end loop;
    return r;
  end function;

  function to_slv4(n : natural) return std_logic_vector is
    variable r : std_logic_vector(3 downto 0);
    variable m : natural := n;
  begin
    for i in 0 to 3 loop
      if m mod 2 = 1 then r(i) := '1'; else r(i) := '0'; end if;
      m := m / 2;
    end loop;
    return r;
  end function;

  function initial_perm(x : block_t) return block_t is
  begin
    return permute(x, IP_T);
  end function;

  function final_perm(x : block_t) return block_t is
  begin
    return permute(x, FP_T);
  end function;

  -- Feistel 関数 f(R, K)：拡大転置 E、鍵との排他的論理和、S-box、転置 P
  function feistel_f(r : std_logic_vector(31 downto 0); k : subkey_t)
    return std_logic_vector is
    variable x   : std_logic_vector(47 downto 0);
    variable six : std_logic_vector(5 downto 0);
    variable s   : std_logic_vector(31 downto 0);
  begin
    x := permute(r, E_T) xor k;
    for b in 1 to 8 loop
      six := x(53 - 6 * b downto 48 - 6 * b);
      s(35 - 4 * b downto 32 - 4 * b) :=
        to_slv4(SBOX(b)(to_nat(six(5) & six(0)), to_nat(six(4 downto 1))));
    end loop;
    return permute(s, P_T);
  end function;

  function round_fn(lr : block_t; k : subkey_t; no_swap : boolean) return block_t is
    variable l, r, f : std_logic_vector(31 downto 0);
  begin
    l := lr(63 downto 32);
    r := lr(31 downto 0);
    f := feistel_f(r, k);
    if no_swap then
      return (l xor f) & r;
    else
      return r & (l xor f);
    end if;
  end function;

  function des_subkeys(key : std_logic_vector(63 downto 0)) return subkeys_t is
    variable cd : std_logic_vector(55 downto 0) := permute(key, PC1_T);
    variable c, d : std_logic_vector(27 downto 0);
    variable ks : subkeys_t;
  begin
    c := cd(55 downto 28);
    d := cd(27 downto 0);
    for i in 1 to 16 loop
      for s in 1 to SHIFTS(i) loop
        c := c(26 downto 0) & c(27);
        d := d(26 downto 0) & d(27);
      end loop;
      ks(i) := permute(c & d, PC2_T);
    end loop;
    return ks;                       -- 1..16 だけを使う
  end function;

  function tdes_subkeys(key : std_logic_vector(191 downto 0)) return subkeys_t is
    variable k1 : subkeys_t := des_subkeys(key(191 downto 128));
    variable k2 : subkeys_t := des_subkeys(key(127 downto 64));
    variable k3 : subkeys_t := des_subkeys(key(63 downto 0));
    variable ks : subkeys_t;
  begin
    for i in 1 to 16 loop
      ks(i)      := k1(i);           -- E(K1)
      ks(16 + i) := k2(17 - i);      -- D(K2)：サブ鍵を逆順に使う
      ks(32 + i) := k3(i);           -- E(K3)
    end loop;
    return ks;
  end function;
end package body;
