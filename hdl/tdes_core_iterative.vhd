-- 反復型：1 ラウンド分の回路を 48 回使い回す
-- 平文を受け付けるクロックで第1ラウンドも計算するので、1 ブロックは 48 クロックで終わる
library ieee;
use ieee.std_logic_1164.all;
use work.tdes_pkg.all;

architecture iterative of tdes_core is
  type state_t is (IDLE, RUN);
  signal state     : state_t := IDLE;
  signal cnt       : integer range 1 to 48 := 1;  -- このクロックで計算するラウンドの番号
  signal lr        : block_t;                     -- L と R を保持するレジスタ
  signal subkeys   : subkeys_t;
  signal round_in  : block_t;
  signal round_out : block_t;
begin
  subkeys   <= tdes_subkeys(key);                 -- 置換と回転だけなので配線になる
  in_ready  <= '1' when state = IDLE else '0';
  -- マルチプレクサ：待機中は新しい平文、計算中は lr をラウンド回路に入れる
  round_in  <= initial_perm(in_data) when state = IDLE else lr;
  round_out <= round_fn(round_in, subkeys(cnt), cnt mod 16 = 0);

  process (clk)
  begin
    if rising_edge(clk) then
      out_valid <= '0';
      case state is
        when IDLE =>
          if in_valid = '1' then                  -- 受け付けと同時に第1ラウンドを計算
            lr    <= round_out;
            cnt   <= 2;
            state <= RUN;
          end if;
        when RUN =>
          if cnt < 48 then
            lr  <= round_out;
            cnt <= cnt + 1;
          else                                    -- 第48ラウンドの結果を出力レジスタへ
            out_data  <= final_perm(round_out);
            out_valid <= '1';
            cnt       <= 1;
            state     <= IDLE;
          end if;
      end case;
      if rst = '1' then
        state     <= IDLE;
        cnt       <= 1;
        out_valid <= '0';
      end if;
    end if;
  end process;
end architecture;
