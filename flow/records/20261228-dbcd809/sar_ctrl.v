module sar_ctrl (busy,
    clk,
    cmp,
    ready,
    rst_n,
    sample_en,
    start,
    valid,
    dac,
    data);
 output busy;
 input clk;
 input cmp;
 input ready;
 input rst_n;
 output sample_en;
 input start;
 output valid;
 output [9:0] dac;
 output [9:0] data;

 wire _000_;
 wire _001_;
 wire _002_;
 wire _003_;
 wire _004_;
 wire _005_;
 wire _006_;
 wire _007_;
 wire _008_;
 wire _009_;
 wire _010_;
 wire _011_;
 wire _012_;
 wire _013_;
 wire _014_;
 wire _015_;
 wire _016_;
 wire _017_;
 wire _018_;
 wire _019_;
 wire _020_;
 wire _021_;
 wire _022_;
 wire _023_;
 wire _024_;
 wire _025_;
 wire _026_;
 wire _027_;
 wire _028_;
 wire _029_;
 wire _030_;
 wire _031_;
 wire _032_;
 wire _033_;
 wire _034_;
 wire _035_;
 wire _036_;
 wire _037_;
 wire _038_;
 wire _039_;
 wire _040_;
 wire _041_;
 wire _042_;
 wire _043_;
 wire _044_;
 wire _045_;
 wire _046_;
 wire _047_;
 wire _048_;
 wire _049_;
 wire _050_;
 wire _051_;
 wire _052_;
 wire _053_;
 wire _054_;
 wire _055_;
 wire _056_;
 wire _057_;
 wire _058_;
 wire _059_;
 wire _060_;
 wire _061_;
 wire _062_;
 wire _063_;
 wire _064_;
 wire _065_;
 wire _066_;
 wire _067_;
 wire _068_;
 wire _069_;
 wire _070_;
 wire _071_;
 wire _072_;
 wire _073_;
 wire _074_;
 wire _075_;
 wire _076_;
 wire _077_;
 wire _078_;
 wire _079_;
 wire _080_;
 wire _081_;
 wire _082_;
 wire _083_;
 wire _084_;
 wire _085_;
 wire _086_;
 wire _087_;
 wire _088_;
 wire _089_;
 wire _090_;
 wire _091_;
 wire _092_;
 wire _093_;
 wire _094_;
 wire _095_;
 wire _096_;
 wire _097_;
 wire _098_;
 wire _099_;
 wire _100_;
 wire _101_;
 wire _102_;
 wire _103_;
 wire _104_;
 wire _105_;
 wire _106_;
 wire _107_;
 wire _108_;
 wire _109_;
 wire _110_;
 wire _111_;
 wire _112_;
 wire _113_;
 wire _114_;
 wire _115_;
 wire _116_;
 wire _117_;
 wire _118_;
 wire net23;
 wire clknet_2_3__leaf_clk;
 wire clknet_2_2__leaf_clk;
 wire net24;
 wire net25;
 wire clknet_2_1__leaf_clk;
 wire net26;
 wire clknet_0_clk;
 wire net21;
 wire net20;
 wire clknet_2_0__leaf_clk;
 wire net22;
 wire [2:0] bit_idx;
 wire [1:0] state;

 sg13cmos5l_inv_1 _119_ (.Y(_085_),
    .A(bit_idx[2]));
 sg13cmos5l_inv_1 _120_ (.Y(_086_),
    .A(cmp));
 sg13cmos5l_inv_1 _121_ (.Y(_087_),
    .A(dac[4]));
 sg13cmos5l_inv_1 _122_ (.Y(_088_),
    .A(start));
 sg13cmos5l_inv_1 _123_ (.Y(_089_),
    .A(data[0]));
 sg13cmos5l_inv_1 _124_ (.Y(_090_),
    .A(data[8]));
 sg13cmos5l_inv_1 _125_ (.Y(_091_),
    .A(data[9]));
 sg13cmos5l_or2_1 _126_ (.X(busy),
    .B(state[1]),
    .A(state[0]));
 sg13cmos5l_nor2_1 _127_ (.A(_088_),
    .B(busy),
    .Y(_000_));
 sg13cmos5l_nor2b_1 _128_ (.A(net25),
    .B_N(_001_),
    .Y(_092_));
 sg13cmos5l_nand2b_1 _129_ (.Y(_093_),
    .B(_001_),
    .A_N(bit_idx[1]));
 sg13cmos5l_nand2b_1 _130_ (.Y(_094_),
    .B(_002_),
    .A_N(bit_idx[2]));
 sg13cmos5l_nor2_1 _131_ (.A(net24),
    .B(_093_),
    .Y(_095_));
 sg13cmos5l_nor2b_1 _132_ (.A(state[0]),
    .B_N(state[1]),
    .Y(_096_));
 sg13cmos5l_nand2b_1 _133_ (.Y(_097_),
    .B(state[1]),
    .A_N(state[0]));
 sg13cmos5l_nor3_1 _134_ (.A(_093_),
    .B(_094_),
    .C(_097_),
    .Y(_098_));
 sg13cmos5l_nand3_1 _135_ (.B(net25),
    .C(_085_),
    .A(_002_),
    .Y(_099_));
 sg13cmos5l_and2_1 _136_ (.A(_001_),
    .B(net25),
    .X(_100_));
 sg13cmos5l_nand2_1 _137_ (.Y(_101_),
    .A(net26),
    .B(net25));
 sg13cmos5l_nor2_1 _138_ (.A(_094_),
    .B(_101_),
    .Y(_102_));
 sg13cmos5l_o21ai_1 _139_ (.B1(cmp),
    .Y(_103_),
    .A1(_093_),
    .A2(_094_));
 sg13cmos5l_o21ai_1 _140_ (.B1(dac[2]),
    .Y(_104_),
    .A1(_094_),
    .A2(_101_));
 sg13cmos5l_nor2_1 _141_ (.A(data[2]),
    .B(net21),
    .Y(_105_));
 sg13cmos5l_a21oi_1 _142_ (.A1(net21),
    .A2(_104_),
    .Y(_003_),
    .B1(_105_));
 sg13cmos5l_nor2_1 _143_ (.A(_001_),
    .B(net25),
    .Y(_106_));
 sg13cmos5l_nor3_1 _144_ (.A(net26),
    .B(net25),
    .C(net24),
    .Y(_107_));
 sg13cmos5l_nand2_1 _145_ (.Y(_108_),
    .A(_002_),
    .B(_107_));
 sg13cmos5l_o21ai_1 _146_ (.B1(dac[1]),
    .Y(_109_),
    .A1(cmp),
    .A2(_108_));
 sg13cmos5l_nor2_1 _147_ (.A(data[1]),
    .B(net21),
    .Y(_110_));
 sg13cmos5l_a21oi_1 _148_ (.A1(net21),
    .A2(_109_),
    .Y(_004_),
    .B1(_110_));
 sg13cmos5l_nand3_1 _149_ (.B(dac[0]),
    .C(_098_),
    .A(cmp),
    .Y(_111_));
 sg13cmos5l_o21ai_1 _150_ (.B1(_111_),
    .Y(_005_),
    .A1(_089_),
    .A2(_098_));
 sg13cmos5l_o21ai_1 _151_ (.B1(_096_),
    .Y(_112_),
    .A1(_093_),
    .A2(_094_));
 sg13cmos5l_nand2b_1 _152_ (.Y(_113_),
    .B(state[0]),
    .A_N(state[1]));
 sg13cmos5l_xnor2_1 _153_ (.Y(_114_),
    .A(state[0]),
    .B(state[1]));
 sg13cmos5l_and2_1 _154_ (.A(_112_),
    .B(_113_),
    .X(_115_));
 sg13cmos5l_xnor2_1 _155_ (.Y(_116_),
    .A(_085_),
    .B(_092_));
 sg13cmos5l_a21oi_1 _156_ (.A1(_096_),
    .A2(_116_),
    .Y(_117_),
    .B1(_115_));
 sg13cmos5l_a21oi_1 _157_ (.A1(_085_),
    .A2(_115_),
    .Y(_006_),
    .B1(_117_));
 sg13cmos5l_nor3_1 _158_ (.A(_100_),
    .B(_106_),
    .C(_112_),
    .Y(_118_));
 sg13cmos5l_a21o_1 _159_ (.A2(_115_),
    .A1(net25),
    .B1(_118_),
    .X(_007_));
 sg13cmos5l_mux2_1 _160_ (.A0(_096_),
    .A1(_115_),
    .S(net26),
    .X(_008_));
 sg13cmos5l_nor2_1 _161_ (.A(net23),
    .B(net24),
    .Y(_030_));
 sg13cmos5l_nand2_1 _162_ (.Y(_031_),
    .A(_092_),
    .B(_030_));
 sg13cmos5l_nand4_1 _163_ (.B(dac[8]),
    .C(_095_),
    .A(net23),
    .Y(_032_),
    .D(_096_));
 sg13cmos5l_o21ai_1 _164_ (.B1(_032_),
    .Y(_009_),
    .A1(_090_),
    .A2(net20));
 sg13cmos5l_nand3_1 _165_ (.B(net25),
    .C(net24),
    .A(_002_),
    .Y(_033_));
 sg13cmos5l_or2_1 _166_ (.X(_034_),
    .B(_033_),
    .A(net26));
 sg13cmos5l_o21ai_1 _167_ (.B1(dac[7]),
    .Y(_035_),
    .A1(cmp),
    .A2(_034_));
 sg13cmos5l_nor2_1 _168_ (.A(data[7]),
    .B(net20),
    .Y(_036_));
 sg13cmos5l_a21oi_1 _169_ (.A1(net20),
    .A2(_035_),
    .Y(_010_),
    .B1(_036_));
 sg13cmos5l_nand2_1 _170_ (.Y(_037_),
    .A(dac[8]),
    .B(_114_));
 sg13cmos5l_nand2_1 _171_ (.Y(_038_),
    .A(_106_),
    .B(_030_));
 sg13cmos5l_o21ai_1 _172_ (.B1(_038_),
    .Y(_039_),
    .A1(_086_),
    .A2(_031_));
 sg13cmos5l_a21oi_1 _173_ (.A1(dac[8]),
    .A2(_031_),
    .Y(_040_),
    .B1(_039_));
 sg13cmos5l_o21ai_1 _174_ (.B1(_037_),
    .Y(_011_),
    .A1(_097_),
    .A2(_040_));
 sg13cmos5l_nor2_1 _175_ (.A(net22),
    .B(_034_),
    .Y(_041_));
 sg13cmos5l_nand2_1 _176_ (.Y(_042_),
    .A(dac[7]),
    .B(_113_));
 sg13cmos5l_nor2_1 _177_ (.A(_041_),
    .B(_042_),
    .Y(_043_));
 sg13cmos5l_o21ai_1 _178_ (.B1(_031_),
    .Y(_044_),
    .A1(_103_),
    .A2(_034_));
 sg13cmos5l_a21o_1 _179_ (.A2(_044_),
    .A1(_096_),
    .B1(_043_),
    .X(_012_));
 sg13cmos5l_and2_1 _180_ (.A(net26),
    .B(_103_),
    .X(_045_));
 sg13cmos5l_nor3_1 _181_ (.A(_112_),
    .B(_033_),
    .C(_045_),
    .Y(_046_));
 sg13cmos5l_nand3_1 _182_ (.B(net24),
    .C(_100_),
    .A(_002_),
    .Y(_047_));
 sg13cmos5l_and2_1 _183_ (.A(dac[6]),
    .B(_113_),
    .X(_048_));
 sg13cmos5l_o21ai_1 _184_ (.B1(_048_),
    .Y(_049_),
    .A1(net22),
    .A2(_047_));
 sg13cmos5l_nand2b_1 _185_ (.Y(_013_),
    .B(_049_),
    .A_N(_046_));
 sg13cmos5l_nand3_1 _186_ (.B(net24),
    .C(_106_),
    .A(net23),
    .Y(_050_));
 sg13cmos5l_or2_1 _187_ (.X(_051_),
    .B(_050_),
    .A(_097_));
 sg13cmos5l_nand2_1 _188_ (.Y(_052_),
    .A(dac[5]),
    .B(_113_));
 sg13cmos5l_mux2_1 _189_ (.A0(_103_),
    .A1(_052_),
    .S(_051_),
    .X(_053_));
 sg13cmos5l_o21ai_1 _190_ (.B1(_053_),
    .Y(_014_),
    .A1(_097_),
    .A2(_047_));
 sg13cmos5l_nand3_1 _191_ (.B(net24),
    .C(_092_),
    .A(net23),
    .Y(_054_));
 sg13cmos5l_o21ai_1 _192_ (.B1(dac[4]),
    .Y(_055_),
    .A1(cmp),
    .A2(_054_));
 sg13cmos5l_mux2_1 _193_ (.A0(_086_),
    .A1(_087_),
    .S(_054_),
    .X(_056_));
 sg13cmos5l_a21oi_1 _194_ (.A1(_050_),
    .A2(_056_),
    .Y(_057_),
    .B1(_097_));
 sg13cmos5l_a21o_1 _195_ (.A2(_114_),
    .A1(dac[4]),
    .B1(_057_),
    .X(_015_));
 sg13cmos5l_or2_1 _196_ (.X(_058_),
    .B(_099_),
    .A(net26));
 sg13cmos5l_o21ai_1 _197_ (.B1(_054_),
    .Y(_059_),
    .A1(net26),
    .A2(_099_));
 sg13cmos5l_a22oi_1 _198_ (.Y(_060_),
    .B1(_059_),
    .B2(_096_),
    .A2(_113_),
    .A1(dac[3]));
 sg13cmos5l_nor4_1 _199_ (.A(net26),
    .B(cmp),
    .C(_097_),
    .D(_099_),
    .Y(_061_));
 sg13cmos5l_nor2_1 _200_ (.A(_060_),
    .B(_061_),
    .Y(_016_));
 sg13cmos5l_and2_1 _201_ (.A(dac[2]),
    .B(_114_),
    .X(_062_));
 sg13cmos5l_o21ai_1 _202_ (.B1(_104_),
    .Y(_063_),
    .A1(_099_),
    .A2(_045_));
 sg13cmos5l_a21o_1 _203_ (.A2(_063_),
    .A1(_096_),
    .B1(_062_),
    .X(_017_));
 sg13cmos5l_a21oi_1 _204_ (.A1(dac[1]),
    .A2(_108_),
    .Y(_064_),
    .B1(_102_));
 sg13cmos5l_o21ai_1 _205_ (.B1(net23),
    .Y(_065_),
    .A1(net24),
    .A2(_093_));
 sg13cmos5l_and2_1 _206_ (.A(_031_),
    .B(_065_),
    .X(_066_));
 sg13cmos5l_a21oi_1 _207_ (.A1(_031_),
    .A2(_065_),
    .Y(_067_),
    .B1(net22));
 sg13cmos5l_nor2b_1 _208_ (.A(_103_),
    .B_N(_107_),
    .Y(_068_));
 sg13cmos5l_a22oi_1 _209_ (.Y(_069_),
    .B1(_067_),
    .B2(_068_),
    .A2(_114_),
    .A1(dac[1]));
 sg13cmos5l_o21ai_1 _210_ (.B1(_069_),
    .Y(_018_),
    .A1(net22),
    .A2(_064_));
 sg13cmos5l_nand3b_1 _211_ (.B(state[1]),
    .C(state[0]),
    .Y(_070_),
    .A_N(ready));
 sg13cmos5l_nand2_1 _212_ (.Y(_019_),
    .A(_114_),
    .B(_070_));
 sg13cmos5l_o21ai_1 _213_ (.B1(dac[9]),
    .Y(_071_),
    .A1(_114_),
    .A2(_038_));
 sg13cmos5l_a221oi_1 _214_ (.B2(_068_),
    .C1(net22),
    .B1(_066_),
    .A1(_100_),
    .Y(_072_),
    .A2(_030_));
 sg13cmos5l_o21ai_1 _215_ (.B1(_071_),
    .Y(_020_),
    .A1(_114_),
    .A2(_072_));
 sg13cmos5l_nand2b_1 _216_ (.Y(_073_),
    .B(_112_),
    .A_N(_114_));
 sg13cmos5l_a22oi_1 _217_ (.Y(_074_),
    .B1(_073_),
    .B2(dac[0]),
    .A2(_098_),
    .A1(cmp));
 sg13cmos5l_o21ai_1 _218_ (.B1(_074_),
    .Y(_021_),
    .A1(_097_),
    .A2(_108_));
 sg13cmos5l_a21o_1 _219_ (.A2(_115_),
    .A1(net23),
    .B1(_067_),
    .X(_022_));
 sg13cmos5l_nor2_1 _220_ (.A(_000_),
    .B(net21),
    .Y(_075_));
 sg13cmos5l_nand2_1 _221_ (.Y(_023_),
    .A(_070_),
    .B(_075_));
 sg13cmos5l_o21ai_1 _222_ (.B1(dac[6]),
    .Y(_076_),
    .A1(cmp),
    .A2(_047_));
 sg13cmos5l_nor2_1 _223_ (.A(data[6]),
    .B(net21),
    .Y(_077_));
 sg13cmos5l_a21oi_1 _224_ (.A1(net21),
    .A2(_076_),
    .Y(_024_),
    .B1(_077_));
 sg13cmos5l_o21ai_1 _225_ (.B1(dac[5]),
    .Y(_078_),
    .A1(cmp),
    .A2(_050_));
 sg13cmos5l_nor2_1 _226_ (.A(data[5]),
    .B(net20),
    .Y(_079_));
 sg13cmos5l_a21oi_1 _227_ (.A1(net20),
    .A2(_078_),
    .Y(_025_),
    .B1(_079_));
 sg13cmos5l_nor2_1 _228_ (.A(data[4]),
    .B(net20),
    .Y(_080_));
 sg13cmos5l_a21oi_1 _229_ (.A1(net20),
    .A2(_055_),
    .Y(_026_),
    .B1(_080_));
 sg13cmos5l_nand2_1 _230_ (.Y(_081_),
    .A(_115_),
    .B(_070_));
 sg13cmos5l_a21o_1 _231_ (.A2(_081_),
    .A1(valid),
    .B1(net21),
    .X(_027_));
 sg13cmos5l_o21ai_1 _232_ (.B1(dac[3]),
    .Y(_082_),
    .A1(cmp),
    .A2(_058_));
 sg13cmos5l_nor2_1 _233_ (.A(data[3]),
    .B(_098_),
    .Y(_083_));
 sg13cmos5l_a21oi_1 _234_ (.A1(_098_),
    .A2(_082_),
    .Y(_028_),
    .B1(_083_));
 sg13cmos5l_nand4_1 _235_ (.B(dac[9]),
    .C(_095_),
    .A(net23),
    .Y(_084_),
    .D(_096_));
 sg13cmos5l_o21ai_1 _236_ (.B1(_084_),
    .Y(_029_),
    .A1(_091_),
    .A2(net20));
 sg13cmos5l_dfrbpq_1 _237_ (.RESET_B(rst_n),
    .D(_023_),
    .Q(state[0]),
    .CLK(clknet_2_0__leaf_clk));
 sg13cmos5l_dfrbpq_1 _238_ (.RESET_B(rst_n),
    .D(_019_),
    .Q(state[1]),
    .CLK(clknet_2_0__leaf_clk));
 sg13cmos5l_dfrbpq_1 _239_ (.RESET_B(rst_n),
    .D(_021_),
    .Q(dac[0]),
    .CLK(clknet_2_2__leaf_clk));
 sg13cmos5l_dfrbpq_1 _240_ (.RESET_B(rst_n),
    .D(_018_),
    .Q(dac[1]),
    .CLK(clknet_2_1__leaf_clk));
 sg13cmos5l_dfrbpq_1 _241_ (.RESET_B(rst_n),
    .D(_017_),
    .Q(dac[2]),
    .CLK(clknet_2_1__leaf_clk));
 sg13cmos5l_dfrbpq_1 _242_ (.RESET_B(rst_n),
    .D(_016_),
    .Q(dac[3]),
    .CLK(clknet_2_1__leaf_clk));
 sg13cmos5l_dfrbpq_1 _243_ (.RESET_B(rst_n),
    .D(_015_),
    .Q(dac[4]),
    .CLK(clknet_2_3__leaf_clk));
 sg13cmos5l_dfrbpq_1 _244_ (.RESET_B(rst_n),
    .D(_014_),
    .Q(dac[5]),
    .CLK(clknet_2_1__leaf_clk));
 sg13cmos5l_dfrbpq_1 _245_ (.RESET_B(rst_n),
    .D(_013_),
    .Q(dac[6]),
    .CLK(clknet_2_1__leaf_clk));
 sg13cmos5l_dfrbpq_1 _246_ (.RESET_B(rst_n),
    .D(_012_),
    .Q(dac[7]),
    .CLK(clknet_2_1__leaf_clk));
 sg13cmos5l_dfrbpq_1 _247_ (.RESET_B(rst_n),
    .D(_011_),
    .Q(dac[8]),
    .CLK(clknet_2_3__leaf_clk));
 sg13cmos5l_dfrbpq_1 _248_ (.RESET_B(rst_n),
    .D(_020_),
    .Q(dac[9]),
    .CLK(clknet_2_3__leaf_clk));
 sg13cmos5l_dfrbpq_1 _249_ (.RESET_B(rst_n),
    .D(_008_),
    .Q(_001_),
    .CLK(clknet_2_1__leaf_clk));
 sg13cmos5l_dfrbpq_1 _250_ (.RESET_B(rst_n),
    .D(_007_),
    .Q(bit_idx[1]),
    .CLK(clknet_2_3__leaf_clk));
 sg13cmos5l_dfrbpq_1 _251_ (.RESET_B(rst_n),
    .D(_006_),
    .Q(bit_idx[2]),
    .CLK(clknet_2_3__leaf_clk));
 sg13cmos5l_dfrbpq_1 _252_ (.RESET_B(rst_n),
    .D(_022_),
    .Q(_002_),
    .CLK(clknet_2_3__leaf_clk));
 sg13cmos5l_dfrbpq_1 _253_ (.RESET_B(rst_n),
    .D(_005_),
    .Q(data[0]),
    .CLK(clknet_2_2__leaf_clk));
 sg13cmos5l_dfrbpq_1 _254_ (.RESET_B(rst_n),
    .D(_004_),
    .Q(data[1]),
    .CLK(clknet_2_2__leaf_clk));
 sg13cmos5l_dfrbpq_1 _255_ (.RESET_B(rst_n),
    .D(_003_),
    .Q(data[2]),
    .CLK(clknet_2_0__leaf_clk));
 sg13cmos5l_dfrbpq_1 _256_ (.RESET_B(rst_n),
    .D(_028_),
    .Q(data[3]),
    .CLK(clknet_2_0__leaf_clk));
 sg13cmos5l_dfrbpq_1 _257_ (.RESET_B(rst_n),
    .D(_026_),
    .Q(data[4]),
    .CLK(clknet_2_2__leaf_clk));
 sg13cmos5l_dfrbpq_1 _258_ (.RESET_B(rst_n),
    .D(_025_),
    .Q(data[5]),
    .CLK(clknet_2_2__leaf_clk));
 sg13cmos5l_dfrbpq_1 _259_ (.RESET_B(rst_n),
    .D(_024_),
    .Q(data[6]),
    .CLK(clknet_2_0__leaf_clk));
 sg13cmos5l_dfrbpq_1 _260_ (.RESET_B(rst_n),
    .D(_010_),
    .Q(data[7]),
    .CLK(clknet_2_2__leaf_clk));
 sg13cmos5l_dfrbpq_1 _261_ (.RESET_B(rst_n),
    .D(_009_),
    .Q(data[8]),
    .CLK(clknet_2_2__leaf_clk));
 sg13cmos5l_dfrbpq_1 _262_ (.RESET_B(rst_n),
    .D(_029_),
    .Q(data[9]),
    .CLK(clknet_2_3__leaf_clk));
 sg13cmos5l_dfrbpq_1 _263_ (.RESET_B(rst_n),
    .D(_027_),
    .Q(valid),
    .CLK(clknet_2_0__leaf_clk));
 sg13cmos5l_dfrbpq_1 _264_ (.RESET_B(rst_n),
    .D(_000_),
    .Q(sample_en),
    .CLK(clknet_2_0__leaf_clk));
 sg13cmos5l_buf_16 clkbuf_0_clk (.X(clknet_0_clk),
    .A(clk));
 sg13cmos5l_buf_16 clkbuf_2_0__f_clk (.X(clknet_2_0__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_16 clkbuf_2_1__f_clk (.X(clknet_2_1__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_16 clkbuf_2_2__f_clk (.X(clknet_2_2__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_16 clkbuf_2_3__f_clk (.X(clknet_2_3__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_1 place20 (.A(_098_),
    .X(net20));
 sg13cmos5l_buf_1 place21 (.A(_098_),
    .X(net21));
 sg13cmos5l_buf_1 place22 (.A(_097_),
    .X(net22));
 sg13cmos5l_buf_1 place23 (.A(_002_),
    .X(net23));
 sg13cmos5l_buf_1 place24 (.A(bit_idx[2]),
    .X(net24));
 sg13cmos5l_buf_1 place25 (.A(bit_idx[1]),
    .X(net25));
 sg13cmos5l_buf_1 place26 (.A(_001_),
    .X(net26));
endmodule
