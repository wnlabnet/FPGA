-- Triple DES 暗号化回路のブラックボックス（entity）
-- 内部構成（architecture）は tdes_core_iterative.vhd と tdes_core_pipelined.vhd の2種類
library ieee;
use ieee.std_logic_1164.all;

entity tdes_core is
  port (
    clk       : in  std_logic;                       -- クロック
    rst       : in  std_logic;                       -- 同期リセット（'1' で初期化）
    key       : in  std_logic_vector(191 downto 0);  -- K1 & K2 & K3（処理中は一定）
    in_valid  : in  std_logic;                       -- in_data が有効な平文である
    in_ready  : out std_logic;                       -- 回路が入力を受け付けられる
    in_data   : in  std_logic_vector(63 downto 0);   -- 平文 1 ブロック
    out_valid : out std_logic;                       -- out_data が有効な暗号文である
    out_data  : out std_logic_vector(63 downto 0)    -- 暗号文 1 ブロック
  );
end entity;
