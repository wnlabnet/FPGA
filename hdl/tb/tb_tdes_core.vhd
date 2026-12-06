-- tdes_core のテストベンチ
-- vectors.txt（Python の参照モデルが生成した期待値）を読み、
-- 平文を送り込んで、出力された暗号文を順に期待値と比較する。
library ieee;
use ieee.std_logic_1164.all;
use ieee.math_real.all;
use std.textio.all;

entity tb_tdes_core is
  generic (
    ARCH       : string  := "iterative";   -- "iterative" または "pipelined"
    GAP_PERCENT: natural := 30;            -- 送り手が in_valid を下げる確率（%）
    VECTORS    : string  := "vectors.txt"
  );
end entity;

architecture sim of tb_tdes_core is
  constant PERIOD : time := 4 ns;          -- 250 MHz
  constant MAXN   : natural := 1024;
  type blocks_t is array (0 to MAXN - 1) of std_logic_vector(63 downto 0);

  signal clk       : std_logic := '0';
  signal rst       : std_logic := '1';
  signal key       : std_logic_vector(191 downto 0);
  signal in_valid  : std_logic := '0';
  signal in_ready  : std_logic;
  signal in_data   : std_logic_vector(63 downto 0) := (others => '0');
  signal out_valid : std_logic;
  signal out_data  : std_logic_vector(63 downto 0);
  signal done      : boolean := false;
  signal cycle     : natural := 0;
begin
  clk <= not clk after PERIOD / 2 when not done;

  -- 被試験回路（DUT）：同じ entity に対して architecture を選ぶ
  g_iter : if ARCH = "iterative" generate
    dut : entity work.tdes_core(iterative)
      port map (clk, rst, key, in_valid, in_ready, in_data, out_valid, out_data);
  end generate;
  g_pipe : if ARCH = "pipelined" generate
    dut : entity work.tdes_core(pipelined)
      port map (clk, rst, key, in_valid, in_ready, in_data, out_valid, out_data);
  end generate;

  process (clk) begin
    if rising_edge(clk) then cycle <= cycle + 1; end if;
  end process;

  -- プロトコルの検査（アサーション）：受け付けた数より多くの出力が出てはならない
  check_count : process (clk)
    variable n_in, n_out : natural := 0;
  begin
    if rising_edge(clk) then
      if in_valid = '1' and in_ready = '1' then
        n_in := n_in + 1;
      end if;
      if out_valid = '1' then
        n_out := n_out + 1;
      end if;
      assert n_out <= n_in
        report "out_valid without a matching input" severity failure;
    end if;
  end process;

  main : process
    file f : text;
    variable l : line;
    variable k1, k2, k3 : std_logic_vector(63 downto 0);
    variable pt, ct : blocks_t;
    variable n, sent, got, first_in, first_out : natural := 0;
    variable s1, s2 : positive := 7;
    variable r : real;
    variable accepted : boolean;
  begin
    -- 期待値の読み込み
    file_open(f, VECTORS, read_mode);
    readline(f, l); hread(l, k1); hread(l, k2); hread(l, k3);
    while not endfile(f) loop
      readline(f, l); hread(l, pt(n)); hread(l, ct(n)); n := n + 1;
    end loop;
    file_close(f);
    key <= k1 & k2 & k3;

    wait until rising_edge(clk);
    wait until rising_edge(clk);
    rst <= '0';

    -- 1 クロックごとに、エッジで成立した転送を数えてから、次の入力を決める。
    -- wait until rising_edge(clk) の直後に読む信号は、エッジ直前の値である。
    while got < n loop
      wait until rising_edge(clk);
      accepted := in_valid = '1' and in_ready = '1';
      if accepted then
        if sent = 0 then first_in := cycle; end if;
        sent := sent + 1;
      end if;
      if out_valid = '1' then
        if got = 0 then first_out := cycle; end if;
        assert out_data = ct(got)
          report "mismatch at block " & integer'image(got) severity failure;
        got := got + 1;
      end if;
      -- 送り手：in_valid を上げたら、受け付けられるまで同じデータを保持する
      if in_valid = '0' or accepted then
        uniform(s1, s2, r);
        if sent < n and r >= real(GAP_PERCENT) / 100.0 then
          in_valid <= '1';
          in_data  <= pt(sent);
        else
          in_valid <= '0';
        end if;
      end if;
    end loop;

    report ARCH & ": PASS " & integer'image(n) & " blocks, latency "
      & integer'image(first_out - first_in) & " cycles, finished at cycle "
      & integer'image(cycle);
    done <= true;
    wait;
  end process;
end architecture;
