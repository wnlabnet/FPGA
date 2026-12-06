-- パイプライン型：48 ラウンド分の回路を並べ、各ラウンドの後にレジスタを置く（48 段）
-- 第1〜16段が DES 暗号化（K1）、第17〜32段が DES 復号（K2）、第33〜48段が DES 暗号化（K3）
library ieee;
use ieee.std_logic_1164.all;
use work.tdes_pkg.all;

architecture pipelined of tdes_core is
  type stage_data_t is array (1 to 48) of block_t;
  signal data    : stage_data_t;                           -- 各段のデータ用レジスタ
  signal valid   : std_logic_vector(1 to 48) := (others => '0');  -- 各段の有効フラグ
  signal subkeys : subkeys_t;
begin
  subkeys  <= tdes_subkeys(key);
  in_ready <= '1';                                         -- 毎クロック受け付ける

  process (clk)
  begin
    if rising_edge(clk) then
      data(1)  <= round_fn(initial_perm(in_data), subkeys(1), false);  -- 第1段
      valid(1) <= in_valid;
      for k in 2 to 48 loop                                -- 第k段：第kラウンドの結果
        data(k)  <= round_fn(data(k - 1), subkeys(k), k mod 16 = 0);
        valid(k) <= valid(k - 1);
      end loop;
      if rst = '1' then
        valid <= (others => '0');
      end if;
    end if;
  end process;

  out_data  <= final_perm(data(48));
  out_valid <= valid(48);
end architecture;
