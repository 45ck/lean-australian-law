import LexAustralis.Provisions
namespace LexAustralis.Provisions
def profiles : Array (List Rule) := #[
  -- act-2017-037
  [⟨.every, (some 736695)⟩],
  -- act-1991-084
  [⟨.every, (some 727431)⟩],
  -- act-2006-080
  [⟨.every, (some 733102)⟩],
  -- act-2009-052
  [⟨.every, (some 733954)⟩],
  -- act-2010-042
  [⟨.every, (some 734168)⟩],
  -- act-2001-072
  [⟨.every, (some 730820)⟩],
  -- act-2016-020
  [⟨.every, (some 736787)⟩],
  -- act-2021-007
  [⟨.every, (some 738125)⟩],
  -- act-2016-063
  [⟨.every, (some 736566)⟩],
  -- act-2013-018
  [⟨.every, (some 735050)⟩],
  -- act-1999-092
  [⟨.every, (some 730213)⟩],
  -- act-2002-071
  [⟨.every, (some 731825)⟩],
  -- act-2003-053
  [⟨.every, (some 731627)⟩],
  -- act-1995-062
  [⟨.every, (some 728659)⟩],
  -- act-2007-080
  [⟨.every, (some 733111)⟩],
  -- act-2007-064
  [⟨.every, (some 733255)⟩],
  -- act-2013-026
  [⟨.every, (some 735373)⟩],
  -- act-1997-154
  [⟨.every, (some 729571)⟩],
  -- act-2013-040
  [⟨(.both (.eq 0 "schedule") (.eq 5 "6.10")), (some 735127)⟩, ⟨(.except (.both (.eq 0 "schedule") (.eq 5 "6.10"))), (some 735288)⟩],
  -- act-2015-050
  [⟨(.either (.both (.eq 0 "body") (.eq 1 "11")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 6 "15"))) (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "16"))))), (some 736695)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 1 "11")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 6 "15"))) (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "16")))))), (some 736298)⟩],
  -- act-1998-017
  [⟨(.both (.eq 0 "body") (.eq 1 "4")), (some 729936)⟩, ⟨(.except (.both (.eq 0 "body") (.eq 1 "4"))), (some 729755)⟩],
  -- act-2017-010
  [⟨(.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.either (.both (.eq 0 "body") (.eq 2 "2.3")) (.either (.both (.eq 0 "body") (.eq 2 "9.1")) (.either (.both (.eq 0 "body") (.eq 2 "9.2")) (.both (.eq 0 "body") (.eq 2 "10.2"))))) (.either (.both (.eq 0 "body") (.eq 3 "11.12")) (.both (.both (.eq 0 "schedule") (.eq 5 "4")) (.except (.eq 6 "2")))))), (some 736580)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.either (.both (.eq 0 "body") (.eq 2 "2.3")) (.either (.both (.eq 0 "body") (.eq 2 "9.1")) (.either (.both (.eq 0 "body") (.eq 2 "9.2")) (.both (.eq 0 "body") (.eq 2 "10.2"))))) (.either (.both (.eq 0 "body") (.eq 3 "11.12")) (.both (.both (.eq 0 "schedule") (.eq 5 "4")) (.except (.eq 6 "2"))))))), (some 736664)⟩],
  -- act-1999-041
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "1")) (.either (.both (.eq 0 "body") (.eq 3 "2")) (.either (.both (.eq 0 "body") (.eq 3 "3")) (.either (.both (.eq 0 "body") (.eq 3 "4")) (.either (.both (.eq 0 "body") (.eq 3 "228")) (.both (.eq 0 "body") (.eq 3 "232"))))))) (.either (.both (.eq 0 "body") (.eq 1 "2.3")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.both (.eq 6 "4") (.eq 7 "3")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "13"))) (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "14")))))))), (some 730010)⟩, ⟨(.either (.both (.eq 0 "schedule") (.both (.eq 5 "4.9") (.eq 8 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4.9") (.eq 8 "3")))), (some 730089)⟩, ⟨(.both (.eq 0 "body") (.both (.eq 3 "61") (.eq 4 "6"))), none⟩, ⟨(.except (.either (.either (.either (.both (.eq 0 "body") (.eq 3 "1")) (.either (.both (.eq 0 "body") (.eq 3 "2")) (.either (.both (.eq 0 "body") (.eq 3 "3")) (.either (.both (.eq 0 "body") (.eq 3 "4")) (.either (.both (.eq 0 "body") (.eq 3 "228")) (.both (.eq 0 "body") (.eq 3 "232"))))))) (.either (.both (.eq 0 "body") (.eq 1 "2.3")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.both (.eq 6 "4") (.eq 7 "3")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "13"))) (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "14")))))))) (.either (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4.9") (.eq 8 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4.9") (.eq 8 "3")))) (.both (.eq 0 "body") (.both (.eq 3 "61") (.eq 4 "6")))))), (some 730032)⟩],
  -- act-1998-133
  [⟨(.either (.both (.eq 0 "body") (.both (.eq 1 "4") (.eq 2 "1"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "60")) (.either (.both (.eq 0 "body") (.eq 3 "72")) (.both (.eq 0 "body") (.eq 3 "74")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "71") (.eq 4 "1"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "73") (.eq 9 "PrivacyCommitteeAct1975-ss4-13"))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.8")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "2"))))))))))), (some 729786)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "30")) (.either (.both (.eq 0 "body") (.eq 3 "31")) (.either (.both (.eq 0 "body") (.eq 3 "61")) (.either (.both (.eq 0 "body") (.eq 3 "64")) (.either (.both (.eq 0 "body") (.eq 3 "65")) (.either (.both (.eq 0 "body") (.eq 3 "66")) (.either (.both (.eq 0 "body") (.eq 3 "67")) (.either (.both (.eq 0 "body") (.eq 3 "68")) (.either (.both (.eq 0 "body") (.eq 3 "69")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.both (.eq 0 "body") (.eq 3 "75"))))))))))))) (.either (.both (.eq 0 "body") (.both (.eq 1 "4") (.eq 2 "2"))) (.either (.both (.eq 0 "body") (.both (.eq 1 "4") (.eq 2 "3"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "71") (.eq 4 "2"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "71") (.eq 4 "3"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "73") (.eq 9 "PrivacyCommitteeAct1975-remainder"))) (.either (.both (.eq 0 "schedule") (.eq 5 "3.1")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.2")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.3")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.4")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.5")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.6")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.7")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "4"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "5"))))))))))))))))))), (some 729906)⟩, ⟨(.either (.both (.eq 0 "body") (.both (.eq 1 "3") (.eq 2 "2"))) (.either (.both (.eq 0 "body") (.eq 3 "62")) (.both (.eq 0 "body") (.eq 3 "63")))), (some 729936)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.both (.eq 1 "4") (.eq 2 "1"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "60")) (.either (.both (.eq 0 "body") (.eq 3 "72")) (.both (.eq 0 "body") (.eq 3 "74")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "71") (.eq 4 "1"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "73") (.eq 9 "PrivacyCommitteeAct1975-ss4-13"))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.8")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "2"))))))))))) (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "30")) (.either (.both (.eq 0 "body") (.eq 3 "31")) (.either (.both (.eq 0 "body") (.eq 3 "61")) (.either (.both (.eq 0 "body") (.eq 3 "64")) (.either (.both (.eq 0 "body") (.eq 3 "65")) (.either (.both (.eq 0 "body") (.eq 3 "66")) (.either (.both (.eq 0 "body") (.eq 3 "67")) (.either (.both (.eq 0 "body") (.eq 3 "68")) (.either (.both (.eq 0 "body") (.eq 3 "69")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.both (.eq 0 "body") (.eq 3 "75"))))))))))))) (.either (.both (.eq 0 "body") (.both (.eq 1 "4") (.eq 2 "2"))) (.either (.both (.eq 0 "body") (.both (.eq 1 "4") (.eq 2 "3"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "71") (.eq 4 "2"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "71") (.eq 4 "3"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "73") (.eq 9 "PrivacyCommitteeAct1975-remainder"))) (.either (.both (.eq 0 "schedule") (.eq 5 "3.1")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.2")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.3")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.4")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.5")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.6")) (.either (.both (.eq 0 "schedule") (.eq 5 "3.7")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "4"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "5"))))))))))))))))))) (.either (.both (.eq 0 "body") (.both (.eq 1 "3") (.eq 2 "2"))) (.either (.both (.eq 0 "body") (.eq 3 "62")) (.both (.eq 0 "body") (.eq 3 "63"))))))), (some 730302)⟩],
  -- act-1998-121
  [⟨(.either (.both (.eq 0 "body") (.eq 3 "4")) (.either (.both (.eq 0 "body") (.eq 3 "126")) (.both (.eq 0 "body") (.eq 3 "137")))), (some 731397)⟩],
  -- act-1988-025
  [⟨.every, (some 725942)⟩],
  -- act-1989-134
  [⟨.every, (some 726367)⟩],
  -- act-1989-164
  [⟨.every, (some 726682)⟩],
  -- act-1989-172
  [⟨.every, (some 726591)⟩],
  -- act-1989-192
  [⟨.every, (some 726468)⟩],
  -- act-1989-208
  [⟨.every, (some 726922)⟩],
  -- act-1990-039
  [⟨.every, (some 726662)⟩],
  -- act-1990-047
  [⟨.every, (some 726649)⟩],
  -- act-1990-064
  [⟨.every, (some 726953)⟩],
  -- act-1990-118
  [⟨.every, (some 726864)⟩],
  -- act-1991-022
  [⟨.every, (some 727198)⟩],
  -- act-1991-069
  [⟨.every, (some 727807)⟩],
  -- act-1991-072
  [⟨.every, (some 727229)⟩],
  -- act-1992-015
  [⟨.every, (some 727333)⟩],
  -- act-1992-039
  [⟨.every, (some 727380)⟩],
  -- act-1993-030
  [⟨.every, (some 727745)⟩],
  -- act-1994-038
  [⟨.every, (some 728309)⟩],
  -- act-1994-065
  [⟨.every, (some 728334)⟩],
  -- act-1994-081
  [⟨.every, (some 728414)⟩],
  -- act-1995-013
  [⟨.every, (some 728475)⟩],
  -- act-1995-028
  [⟨.every, (some 728475)⟩],
  -- act-1995-075
  [⟨.every, (some 728750)⟩],
  -- act-1996-077
  [⟨.every, (some 728997)⟩],
  -- act-1996-086
  [⟨.every, (some 729025)⟩],
  -- act-1997-065
  [⟨.every, (some 729268)⟩],
  -- act-1997-090
  [⟨.every, (some 729532)⟩],
  -- act-1997-136
  [⟨.every, (some 729449)⟩],
  -- act-1997-156
  [⟨.every, (some 729936)⟩],
  -- act-1997-157
  [⟨.every, (some 729571)⟩],
  -- act-1998-082
  [⟨.every, (some 729702)⟩],
  -- act-1998-114
  [⟨.every, (some 729814)⟩],
  -- act-1998-115
  [⟨.every, (some 729814)⟩],
  -- act-1998-127
  [⟨.every, (some 729793)⟩],
  -- act-1998-139
  [⟨.every, (some 729930)⟩],
  -- act-1998-173
  [⟨.every, (some 730575)⟩],
  -- act-1999-046
  [⟨.every, (some 730205)⟩],
  -- act-1999-093
  [⟨.every, (some 730213)⟩],
  -- act-2000-002
  [⟨.every, (some 730486)⟩],
  -- act-2001-045
  [⟨.every, (some 730693)⟩],
  -- act-2001-102
  [⟨.every, (some 731397)⟩],
  -- act-2001-107
  [⟨.every, (some 730851)⟩],
  -- act-2001-120
  [⟨.every, (some 731403)⟩],
  -- act-2001-129
  [⟨.every, (some 730851)⟩],
  -- act-2002-027
  [⟨.every, (some 731557)⟩],
  -- act-2002-066
  [⟨.every, (some 731459)⟩],
  -- act-2002-088
  [⟨.every, (some 731274)⟩],
  -- act-2002-115
  [⟨.every, (some 731197)⟩],
  -- act-2003-011
  [⟨.every, (some 731407)⟩],
  -- act-2003-020
  [⟨.every, (some 731489)⟩],
  -- act-2003-021
  [⟨.every, (some 731489)⟩],
  -- act-2004-019
  [⟨.every, (some 731679)⟩],
  -- act-2004-072
  [⟨.every, (some 731914)⟩],
  -- act-2004-106
  [⟨.every, (some 732037)⟩],
  -- act-2005-047
  [⟨.every, (some 732226)⟩],
  -- act-2006-012
  [⟨.every, (some 732677)⟩],
  -- act-2007-007
  [⟨.every, (some 733447)⟩],
  -- act-2007-008
  [⟨.every, (some 732996)⟩],
  -- act-2007-090
  [⟨.every, (some 733224)⟩],
  -- act-2007-091
  [⟨.every, (some 733224)⟩],
  -- act-2008-095
  [⟨.every, (some 733528)⟩],
  -- act-2009-053
  [⟨.every, (some 733605)⟩],
  -- act-2010-131
  [⟨.every, (some 734318)⟩],
  -- act-2011-023
  [⟨.every, (some 734319)⟩],
  -- act-2011-070
  [⟨.every, (some 734503)⟩],
  -- act-2012-051
  [⟨.every, (some 735034)⟩],
  -- act-2013-073
  [⟨.every, (some 735293)⟩],
  -- act-2013-096
  [⟨.every, (some 735582)⟩],
  -- act-2013-097
  [⟨.every, (some 735903)⟩],
  -- act-2014-041
  [⟨.every, (some 735570)⟩],
  -- act-2014-072
  [⟨.every, (some 735586)⟩],
  -- act-2014-074
  [⟨.every, (some 735599)⟩],
  -- act-2015-051
  [⟨.every, (some 736298)⟩],
  -- act-2017-015
  [⟨.every, (some 736938)⟩],
  -- act-2017-066
  [⟨.every, (some 736876)⟩],
  -- act-2018-044
  [⟨.every, (some 737241)⟩],
  -- act-2018-060
  [⟨.every, (some 737607)⟩],
  -- act-2020-012
  [⟨.every, (some 737876)⟩],
  -- act-2022-009
  [⟨.every, (some 738337)⟩],
  -- act-2022-060
  [⟨.every, (some 738536)⟩],
  -- act-1993-068
  [⟨(.both (.eq 0 "body") (.eq 3 "9")), (some 728156)⟩, ⟨(.except (.both (.eq 0 "body") (.eq 3 "9"))), (some 727929)⟩],
  -- act-1993-069
  [⟨(.both (.eq 0 "body") (.eq 3 "10")), (some 728173)⟩, ⟨(.except (.both (.eq 0 "body") (.eq 3 "10"))), (some 727929)⟩],
  -- act-1996-037
  [⟨(.both (.eq 0 "schedule") (.eq 5 "2.12")), (some 729571)⟩, ⟨(.except (.both (.eq 0 "schedule") (.eq 5 "2.12"))), (some 728872)⟩],
  -- act-1997-020
  [⟨(.either (.both (.eq 0 "body") (.eq 3 "9")) (.both (.eq 0 "schedule") (.both (.eq 5 "1.6") (.eq 8 "1")))), (some 729615)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 3 "9")) (.both (.eq 0 "schedule") (.both (.eq 5 "1.6") (.eq 8 "1"))))), (some 729736)⟩],
  -- act-1997-054
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "60")) (.either (.both (.eq 0 "body") (.eq 3 "61")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.both (.eq 0 "body") (.eq 3 "73"))))) (.both (.eq 0 "schedule") (.eq 5 "1"))), (some 729356)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 3 "60")) (.either (.both (.eq 0 "body") (.eq 3 "61")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.both (.eq 0 "body") (.eq 3 "73"))))) (.both (.eq 0 "schedule") (.eq 5 "1")))), (some 729485)⟩],
  -- act-2000-069
  [⟨(.both (.eq 0 "body") (.eq 3 "10")), (some 732859)⟩, ⟨(.except (.both (.eq 0 "body") (.eq 3 "10"))), (some 730369)⟩],
  -- act-2001-058
  [⟨(.both (.eq 0 "schedule") (.eq 5 "3.8")), (some 730691)⟩, ⟨(.except (.both (.eq 0 "schedule") (.eq 5 "3.8"))), (some 730766)⟩],
  -- act-2007-069
  [⟨(.both (.eq 0 "body") (.both (.eq 3 "6") (.eq 4 "1"))), (some 733832)⟩, ⟨(.except (.both (.eq 0 "body") (.both (.eq 3 "6") (.eq 4 "1")))), (some 733773)⟩],
  -- act-2021-038
  [⟨(.both (.eq 0 "body") (.eq 3 "19")), (some 738825)⟩, ⟨(.except (.both (.eq 0 "body") (.eq 3 "19"))), (some 738460)⟩],
  -- act-1991-053
  [⟨(.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.both (.eq 1 "5") (.eq 2 "1"))) (.either (.both (.eq 0 "body") (.eq 3 "35")) (.either (.both (.eq 0 "body") (.eq 3 "39")) (.both (.eq 0 "body") (.eq 3 "70")))))), (some 727179)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.both (.eq 1 "5") (.eq 2 "1"))) (.either (.both (.eq 0 "body") (.eq 3 "35")) (.either (.both (.eq 0 "body") (.eq 3 "39")) (.both (.eq 0 "body") (.eq 3 "70"))))))), (some 727198)⟩],
  -- act-1994-088
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "3")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.both (.eq 0 "body") (.eq 1 "5"))))) (.both (.eq 0 "body") (.eq 3 "54"))), (some 728281)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "3")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.both (.eq 0 "body") (.eq 1 "5"))))) (.both (.eq 0 "body") (.eq 3 "54")))), (some 728294)⟩],
  -- act-2002-064
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.both (.eq 0 "body") (.eq 1 "2"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "60")) (.either (.both (.eq 0 "body") (.eq 3 "61")) (.both (.eq 0 "body") (.eq 3 "62")))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.both (.eq 0 "schedule") (.eq 5 "3.3")))))), (some 731134)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.both (.eq 0 "body") (.eq 1 "2"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "60")) (.either (.both (.eq 0 "body") (.eq 3 "61")) (.both (.eq 0 "body") (.eq 3 "62")))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.both (.eq 0 "schedule") (.eq 5 "3.3"))))))), (some 731799)⟩],
  -- act-2016-042
  [⟨(.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 3 "6")) (.either (.both (.eq 0 "body") (.eq 3 "7")) (.either (.both (.eq 0 "body") (.eq 3 "8")) (.either (.both (.eq 0 "body") (.eq 3 "9")) (.either (.both (.eq 0 "body") (.eq 3 "11")) (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.both (.eq 0 "body") (.eq 3 "28")))))))))), (some 736314)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 3 "6")) (.either (.both (.eq 0 "body") (.eq 3 "7")) (.either (.both (.eq 0 "body") (.eq 3 "8")) (.either (.both (.eq 0 "body") (.eq 3 "9")) (.either (.both (.eq 0 "body") (.eq 3 "11")) (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.both (.eq 0 "body") (.eq 3 "28"))))))))))), (some 736389)⟩],
  -- act-1989-076
  [⟨(.both (.eq 0 "body") (.eq 3 "9")), (some 726759)⟩, ⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "17")) (.both (.eq 0 "body") (.eq 3 "34"))) (.either (.both (.eq 0 "schedule") (.eq 5 "3")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "29"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "30"))))))))))), (some 726468)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 3 "9")) (.either (.either (.both (.eq 0 "body") (.eq 3 "17")) (.both (.eq 0 "body") (.eq 3 "34"))) (.either (.both (.eq 0 "schedule") (.eq 5 "3")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "29"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "30"))))))))))))), (some 726302)⟩],
  -- act-1989-165
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "10")) (.either (.both (.eq 0 "body") (.eq 3 "11")) (.either (.both (.eq 0 "body") (.eq 3 "12")) (.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.eq 3 "14")) (.either (.both (.eq 0 "body") (.eq 3 "15")) (.either (.both (.eq 0 "body") (.eq 3 "16")) (.either (.both (.eq 0 "body") (.eq 3 "17")) (.either (.both (.eq 0 "body") (.eq 3 "19")) (.either (.both (.eq 0 "body") (.eq 3 "20")) (.either (.both (.eq 0 "body") (.eq 3 "21")) (.either (.both (.eq 0 "body") (.eq 3 "22")) (.either (.both (.eq 0 "body") (.eq 3 "23")) (.either (.both (.eq 0 "body") (.eq 3 "24")) (.either (.both (.eq 0 "body") (.eq 3 "25")) (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.either (.both (.eq 0 "body") (.eq 3 "28")) (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "30")) (.either (.both (.eq 0 "body") (.eq 3 "31")) (.both (.eq 0 "body") (.eq 3 "32"))))))))))))))))))))))) (.both (.eq 0 "schedule") (.eq 5 "2"))), (some 726802)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "33")) (.either (.both (.eq 0 "body") (.eq 3 "34")) (.either (.both (.eq 0 "body") (.eq 3 "35")) (.either (.both (.eq 0 "body") (.eq 3 "36")) (.either (.both (.eq 0 "body") (.eq 3 "37")) (.either (.both (.eq 0 "body") (.eq 3 "38")) (.either (.both (.eq 0 "body") (.eq 3 "39")) (.either (.both (.eq 0 "body") (.eq 3 "40")) (.both (.eq 0 "body") (.eq 3 "41")))))))))), (some 726682)⟩, ⟨(.except (.either (.either (.either (.both (.eq 0 "body") (.eq 3 "10")) (.either (.both (.eq 0 "body") (.eq 3 "11")) (.either (.both (.eq 0 "body") (.eq 3 "12")) (.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.eq 3 "14")) (.either (.both (.eq 0 "body") (.eq 3 "15")) (.either (.both (.eq 0 "body") (.eq 3 "16")) (.either (.both (.eq 0 "body") (.eq 3 "17")) (.either (.both (.eq 0 "body") (.eq 3 "19")) (.either (.both (.eq 0 "body") (.eq 3 "20")) (.either (.both (.eq 0 "body") (.eq 3 "21")) (.either (.both (.eq 0 "body") (.eq 3 "22")) (.either (.both (.eq 0 "body") (.eq 3 "23")) (.either (.both (.eq 0 "body") (.eq 3 "24")) (.either (.both (.eq 0 "body") (.eq 3 "25")) (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.either (.both (.eq 0 "body") (.eq 3 "28")) (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "30")) (.either (.both (.eq 0 "body") (.eq 3 "31")) (.both (.eq 0 "body") (.eq 3 "32"))))))))))))))))))))))) (.both (.eq 0 "schedule") (.eq 5 "2"))) (.either (.both (.eq 0 "body") (.eq 3 "33")) (.either (.both (.eq 0 "body") (.eq 3 "34")) (.either (.both (.eq 0 "body") (.eq 3 "35")) (.either (.both (.eq 0 "body") (.eq 3 "36")) (.either (.both (.eq 0 "body") (.eq 3 "37")) (.either (.both (.eq 0 "body") (.eq 3 "38")) (.either (.both (.eq 0 "body") (.eq 3 "39")) (.either (.both (.eq 0 "body") (.eq 3 "40")) (.both (.eq 0 "body") (.eq 3 "41")))))))))))), (some 726510)⟩],
  -- act-1990-013
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "1")) (.either (.both (.eq 0 "body") (.eq 3 "2")) (.either (.both (.eq 0 "body") (.eq 3 "3")) (.either (.both (.eq 0 "body") (.eq 3 "4")) (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "30")) (.either (.both (.eq 0 "body") (.eq 3 "31")) (.both (.eq 0 "body") (.eq 3 "34"))))))))) (.both (.eq 0 "schedule") (.eq 5 "1"))), (some 726778)⟩, ⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "40")) (.both (.eq 0 "body") (.eq 3 "44"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "43") (.eq 4 "2"))) (.both (.eq 0 "schedule") (.eq 5 "2")))), (some 726815)⟩, ⟨(.both (.eq 0 "body") (.eq 3 "8")), (some 731763)⟩, ⟨(.except (.either (.either (.either (.both (.eq 0 "body") (.eq 3 "1")) (.either (.both (.eq 0 "body") (.eq 3 "2")) (.either (.both (.eq 0 "body") (.eq 3 "3")) (.either (.both (.eq 0 "body") (.eq 3 "4")) (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "30")) (.either (.both (.eq 0 "body") (.eq 3 "31")) (.both (.eq 0 "body") (.eq 3 "34"))))))))) (.both (.eq 0 "schedule") (.eq 5 "1"))) (.either (.either (.either (.both (.eq 0 "body") (.eq 3 "40")) (.both (.eq 0 "body") (.eq 3 "44"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "43") (.eq 4 "2"))) (.both (.eq 0 "schedule") (.eq 5 "2")))) (.both (.eq 0 "body") (.eq 3 "8"))))), (some 727807)⟩],
  -- act-2001-127
  [⟨(.either (.both (.eq 0 "body") (.eq 3 "44")) (.either (.both (.eq 0 "body") (.both (.eq 3 "210") (.eq 4 "1"))) (.either (.both (.eq 0 "body") (.eq 3 "211")) (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 6 "1")))))), (some 730861)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "46")) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 8 "3")))), (some 731033)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 3 "44")) (.either (.both (.eq 0 "body") (.both (.eq 3 "210") (.eq 4 "1"))) (.either (.both (.eq 0 "body") (.eq 3 "211")) (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 6 "1")))))) (.either (.both (.eq 0 "body") (.eq 3 "46")) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 8 "3")))))), (some 730942)⟩],
  -- act-2008-094
  [⟨(.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.both (.eq 3 "14") (.eq 4 "2"))) (.both (.eq 0 "body") (.both (.eq 3 "14") (.eq 4 "3"))))), (some 733773)⟩, ⟨(.both (.eq 0 "schedule") (.eq 5 "2.4")), (some 735750)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.both (.eq 3 "14") (.eq 4 "2"))) (.both (.eq 0 "body") (.both (.eq 3 "14") (.eq 4 "3"))))) (.both (.eq 0 "schedule") (.eq 5 "2.4")))), (some 733589)⟩],
  -- act-2010-127
  [⟨(.either (.both (.eq 0 "body") (.both (.eq 3 "25") (.eq 4 "1"))) (.both (.eq 0 "body") (.both (.eq 3 "25") (.eq 4 "3")))), (some 735477)⟩, ⟨(.both (.eq 0 "body") (.eq 3 "35")), (some 734928)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.both (.eq 3 "25") (.eq 4 "1"))) (.both (.eq 0 "body") (.both (.eq 3 "25") (.eq 4 "3")))) (.both (.eq 0 "body") (.eq 3 "35")))), (some 734747)⟩],
  -- act-1987-257
  [⟨(.both (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "2")) (.both (.eq 0 "body") (.eq 1 "9")))) (.except (.both (.eq 0 "body") (.eq 3 "97")))), (some 726284)⟩, ⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "3")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.either (.both (.eq 0 "body") (.eq 1 "6")) (.both (.eq 0 "body") (.eq 1 "7"))))) (.both (.eq 0 "schedule") (.eq 5 "1"))), (some 726315)⟩, ⟨(.both (.eq 0 "body") (.eq 1 "5")), (some 726335)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 1 "8")) (.either (.both (.eq 0 "body") (.eq 3 "97")) (.both (.eq 0 "schedule") (.eq 5 "2")))), none⟩],
  -- act-2003-043
  [⟨(.either (.both (.eq 0 "body") (.both (.eq 3 "92") (.eq 4 "2"))) (.either (.both (.eq 0 "body") (.eq 3 "102")) (.either (.both (.eq 0 "body") (.eq 3 "103")) (.either (.both (.eq 0 "body") (.eq 3 "104")) (.either (.both (.eq 0 "body") (.eq 3 "105")) (.both (.eq 0 "body") (.eq 3 "106"))))))), none⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "93")) (.both (.eq 0 "body") (.eq 3 "96"))), (some 733042)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.both (.eq 3 "92") (.eq 4 "2"))) (.either (.both (.eq 0 "body") (.eq 3 "102")) (.either (.both (.eq 0 "body") (.eq 3 "103")) (.either (.both (.eq 0 "body") (.eq 3 "104")) (.either (.both (.eq 0 "body") (.eq 3 "105")) (.both (.eq 0 "body") (.eq 3 "106"))))))) (.either (.both (.eq 0 "body") (.eq 3 "93")) (.both (.eq 0 "body") (.eq 3 "96"))))), (some 731634)⟩],
  -- act-2008-100
  [⟨(.both (.eq 0 "schedule") (.eq 5 "2.4")), none⟩, ⟨(.except (.both (.eq 0 "schedule") (.eq 5 "2.4"))), (some 733458)⟩],
  -- act-1998-011
  [⟨(.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.1") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.eq 5 "6.4")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.5")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.8")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.9")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.19")) (.both (.eq 0 "schedule") (.both (.eq 5 "6.21") (.eq 8 "1")))))))))), none⟩, ⟨(.except (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 6 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.1") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.eq 5 "6.4")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.5")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.8")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.9")) (.either (.both (.eq 0 "schedule") (.eq 5 "6.19")) (.both (.eq 0 "schedule") (.both (.eq 5 "6.21") (.eq 8 "1"))))))))))), (some 730364)⟩],
  -- act-1997-076
  [⟨(.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 9 "CommunityServicesDivision"))) (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 1 "1")))), (some 729755)⟩, ⟨(.except (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 9 "CommunityServicesDivision"))) (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 1 "1"))))), (some 729668)⟩],
  -- act-2003-062
  [⟨(.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 8 "1") (.eq 9 "ShopsAndIndustriesAct1962-Part6-Division4")))), (some 731672)⟩, ⟨(.except (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 8 "1") (.eq 9 "ShopsAndIndustriesAct1962-Part6-Division4"))))), (some 731825)⟩],
  -- act-1997-140
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.either (.both (.eq 0 "body") (.eq 1 "8")) (.both (.eq 0 "body") (.eq 1 "10"))))) (.either (.either (.both (.eq 0 "body") (.eq 3 "101")) (.either (.both (.eq 0 "body") (.eq 3 "103")) (.either (.both (.eq 0 "body") (.eq 3 "105")) (.either (.both (.eq 0 "body") (.eq 3 "108")) (.either (.both (.eq 0 "body") (.eq 3 "110")) (.either (.both (.eq 0 "body") (.eq 3 "111")) (.either (.both (.eq 0 "body") (.eq 3 "112")) (.either (.both (.eq 0 "body") (.eq 3 "113")) (.either (.both (.eq 0 "body") (.eq 3 "114")) (.either (.both (.eq 0 "body") (.eq 3 "115")) (.both (.eq 0 "body") (.eq 3 "116")))))))))))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1.3") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1.3") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.eq 5 "1.5")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 6 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 6 "5"))))))))), (some 729541)⟩, ⟨(.both (.eq 0 "body") (.eq 3 "60")), (some 729936)⟩, ⟨(.except (.either (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.either (.both (.eq 0 "body") (.eq 1 "8")) (.both (.eq 0 "body") (.eq 1 "10"))))) (.either (.either (.both (.eq 0 "body") (.eq 3 "101")) (.either (.both (.eq 0 "body") (.eq 3 "103")) (.either (.both (.eq 0 "body") (.eq 3 "105")) (.either (.both (.eq 0 "body") (.eq 3 "108")) (.either (.both (.eq 0 "body") (.eq 3 "110")) (.either (.both (.eq 0 "body") (.eq 3 "111")) (.either (.both (.eq 0 "body") (.eq 3 "112")) (.either (.both (.eq 0 "body") (.eq 3 "113")) (.either (.both (.eq 0 "body") (.eq 3 "114")) (.either (.both (.eq 0 "body") (.eq 3 "115")) (.both (.eq 0 "body") (.eq 3 "116")))))))))))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1.3") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1.3") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.eq 5 "1.5")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 6 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 6 "5"))))))))) (.both (.eq 0 "body") (.eq 3 "60")))), (some 729633)⟩],
  -- act-2013-105
  [⟨(.either (.both (.eq 0 "body") (.eq 3 "145")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.1") (.eq 8 "8"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.2") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.2") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.2") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "4"))) (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "8")))))))))))))), (some 736870)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 3 "145")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.1") (.eq 8 "8"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.2") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.2") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.2") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "4"))) (.both (.eq 0 "schedule") (.both (.eq 5 "6.6") (.eq 8 "8"))))))))))))))), (some 735538)⟩],
  -- act-2012-074
  [⟨(.either (.both (.both (.eq 0 "body") (.eq 1 "1")) (.except (.either (.both (.eq 0 "body") (.both (.eq 3 "3") (.eq 10 "b"))) (.both (.eq 0 "body") (.both (.eq 3 "3") (.eq 10 "c")))))) (.either (.both (.eq 0 "body") (.eq 1 "2")) (.either (.both (.both (.eq 0 "body") (.eq 1 "5")) (.except (.both (.eq 0 "body") (.eq 3 "104")))) (.either (.both (.both (.eq 0 "schedule") (.eq 5 "2")) (.except (.eq 1 "2"))) (.either (.both (.eq 0 "schedule") (.eq 5 "3.3")) (.both (.eq 0 "schedule") (.eq 5 "3.6"))))))), (some 734869)⟩, ⟨(.except (.either (.both (.both (.eq 0 "body") (.eq 1 "1")) (.except (.either (.both (.eq 0 "body") (.both (.eq 3 "3") (.eq 10 "b"))) (.both (.eq 0 "body") (.both (.eq 3 "3") (.eq 10 "c")))))) (.either (.both (.eq 0 "body") (.eq 1 "2")) (.either (.both (.both (.eq 0 "body") (.eq 1 "5")) (.except (.both (.eq 0 "body") (.eq 3 "104")))) (.either (.both (.both (.eq 0 "schedule") (.eq 5 "2")) (.except (.eq 1 "2"))) (.either (.both (.eq 0 "schedule") (.eq 5 "3.3")) (.both (.eq 0 "schedule") (.eq 5 "3.6")))))))), (some 735050)⟩],
  -- act-1999-080
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.both (.eq 0 "body") (.eq 1 "8")))) (.either (.either (.both (.eq 0 "body") (.eq 3 "40")) (.either (.both (.eq 0 "body") (.eq 3 "44")) (.either (.both (.eq 0 "body") (.eq 3 "71")) (.either (.both (.eq 0 "body") (.eq 3 "72")) (.either (.both (.eq 0 "body") (.eq 3 "73")) (.either (.both (.eq 0 "body") (.eq 3 "102")) (.either (.both (.eq 0 "body") (.eq 3 "105")) (.either (.both (.eq 0 "body") (.eq 3 "109")) (.either (.both (.eq 0 "body") (.eq 3 "110")) (.either (.both (.eq 0 "body") (.eq 3 "111")) (.either (.both (.eq 0 "body") (.eq 3 "112")) (.either (.both (.eq 0 "body") (.eq 3 "113")) (.either (.both (.eq 0 "body") (.eq 3 "116")) (.either (.both (.eq 0 "body") (.eq 3 "119")) (.either (.both (.eq 0 "body") (.eq 3 "120")) (.either (.both (.eq 0 "body") (.eq 3 "122")) (.both (.eq 0 "body") (.eq 3 "123")))))))))))))))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "106") (.eq 4 "1"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "106") (.both (.eq 4 "2") (.eq 10 "e")))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 6 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.4") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.4") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.5") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "8"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "9"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "10"))) (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "11"))))))))))))))))))))), (some 730120)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.both (.eq 0 "body") (.eq 1 "8")))) (.either (.either (.both (.eq 0 "body") (.eq 3 "40")) (.either (.both (.eq 0 "body") (.eq 3 "44")) (.either (.both (.eq 0 "body") (.eq 3 "71")) (.either (.both (.eq 0 "body") (.eq 3 "72")) (.either (.both (.eq 0 "body") (.eq 3 "73")) (.either (.both (.eq 0 "body") (.eq 3 "102")) (.either (.both (.eq 0 "body") (.eq 3 "105")) (.either (.both (.eq 0 "body") (.eq 3 "109")) (.either (.both (.eq 0 "body") (.eq 3 "110")) (.either (.both (.eq 0 "body") (.eq 3 "111")) (.either (.both (.eq 0 "body") (.eq 3 "112")) (.either (.both (.eq 0 "body") (.eq 3 "113")) (.either (.both (.eq 0 "body") (.eq 3 "116")) (.either (.both (.eq 0 "body") (.eq 3 "119")) (.either (.both (.eq 0 "body") (.eq 3 "120")) (.either (.both (.eq 0 "body") (.eq 3 "122")) (.both (.eq 0 "body") (.eq 3 "123")))))))))))))))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "106") (.eq 4 "1"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "106") (.both (.eq 4 "2") (.eq 10 "e")))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "2") (.eq 6 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.4") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.4") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.5") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "8"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "9"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "10"))) (.both (.eq 0 "schedule") (.both (.eq 5 "3.6") (.eq 8 "11")))))))))))))))))))))), (some 730302)⟩],
  -- act-2020-044
  [⟨(.both (.eq 0 "body") (.eq 1 "3")), (some 737911)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 1 "7")) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "2"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "3"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "4"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "5"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "9")) (.either (.both (.eq 0 "body") (.eq 3 "45")) (.either (.both (.eq 0 "body") (.eq 3 "62")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.both (.eq 0 "body") (.eq 3 "78")))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "20") (.eq 10 "b"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "21") (.both (.eq 4 "1") (.eq 10 "b")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "23") (.both (.eq 4 "1") (.eq 10 "b")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "23") (.both (.eq 4 "1") (.eq 10 "e")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "31") (.eq 4 "5"))) (.both (.eq 0 "body") (.both (.eq 3 "66") (.eq 4 "4")))))))))))))), (some 737972)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 1 "3")) (.either (.both (.eq 0 "body") (.eq 1 "7")) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "2"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "3"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "4"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "8") (.eq 4 "5"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "9")) (.either (.both (.eq 0 "body") (.eq 3 "45")) (.either (.both (.eq 0 "body") (.eq 3 "62")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.both (.eq 0 "body") (.eq 3 "78")))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "20") (.eq 10 "b"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "21") (.both (.eq 4 "1") (.eq 10 "b")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "23") (.both (.eq 4 "1") (.eq 10 "b")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "23") (.both (.eq 4 "1") (.eq 10 "e")))) (.either (.both (.eq 0 "body") (.both (.eq 3 "31") (.eq 4 "5"))) (.both (.eq 0 "body") (.both (.eq 3 "66") (.eq 4 "4")))))))))))))))), (some 737768)⟩],
  -- act-2000-042
  [⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 3 "1")) (.either (.both (.eq 0 "body") (.eq 3 "2")) (.both (.eq 0 "body") (.eq 3 "23")))) (.both (.eq 0 "schedule") (.eq 5 "1.2")))), (some 730773)⟩],
  -- act-2012-066
  [⟨(.except (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.2") (.both (.eq 8 "13") (.eq 9 "CriminalAssetsRecoveryAct1990-s62(4)")))) (.both (.eq 0 "schedule") (.both (.eq 5 "5.11") (.eq 8 "3"))))), (some 734781)⟩],
  -- act-2018-011
  [⟨(.except (.either (.both (.eq 0 "schedule") (.eq 5 "3.3")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.12") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.12") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.12") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.12") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.12") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.13") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.13") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.13") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.13") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3.13") (.eq 8 "7"))) (.both (.eq 0 "schedule") (.both (.eq 5 "3.14") (.eq 8 "5"))))))))))))))), (some 736933)⟩],
  -- act-2019-013
  [⟨(.except (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "56"))) (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "57"))))))))), (some 737607)⟩],
  -- act-2018-067
  [⟨(.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 1 "3"))), (some 737029)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 3 "16")) (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 1 "3"))))), (some 737045)⟩],
  -- act-2022-073
  [⟨(.both (.eq 0 "schedule") (.eq 5 "5.32")), (some 738568)⟩],
  -- act-2018-054
  [⟨(.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "10"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "12"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "13"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "14"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "15"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "20"))) (.both (.eq 0 "schedule") (.eq 5 "2.4"))))))))), (some 737031)⟩, ⟨(.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "8"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "9"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "11"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "17"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "18"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 8 "19"))) (.either (.both (.eq 0 "schedule") (.eq 5 "2.1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2.2")) (.both (.eq 0 "schedule") (.eq 5 "2.3")))))))))))))))), (some 737199)⟩],
  -- act-2016-052
  [⟨(.either (.both (.eq 0 "body") (.eq 3 "3")) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2.1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2.2")) (.either (.both (.eq 0 "schedule") (.eq 5 "2.4")) (.either (.both (.eq 0 "schedule") (.eq 5 "2.5")) (.both (.eq 0 "schedule") (.eq 5 "2.7")))))))), (some 738337)⟩, ⟨(.both (.eq 0 "schedule") (.eq 5 "2.3")), none⟩],
  -- act-2002-103
  [⟨(.except (.both (.eq 0 "body") (.eq 1 "8A"))), (some 732281)⟩],
  -- act-1988-035
  [⟨.every, (some 726174)⟩],
  -- act-1988-109
  [⟨.every, (some 726118)⟩],
  -- act-1991-004
  [⟨.every, (some 727074)⟩],
  -- act-1993-033
  [⟨.every, (some 727745)⟩],
  -- act-2000-008
  [⟨.every, (some 730826)⟩],
  -- act-2001-080
  [⟨.every, (some 730851)⟩],
  -- act-2007-093
  [⟨.every, (some 733594)⟩],
  -- act-2011-059
  [⟨.every, (some 734685)⟩],
  -- act-1988-111
  [⟨.every, (some 726118)⟩],
  -- act-1997-110
  [⟨.every, (some 729513)⟩],
  -- act-1998-105
  [⟨.every, (some 729818)⟩],
  -- act-2003-039
  [⟨.every, (some 732190)⟩],
  -- act-2006-040
  [⟨.every, (some 732555)⟩],
  -- act-1989-090
  [⟨(.both (.eq 0 "body") (.both (.eq 1 "2") (.eq 2 "4"))), (some 733042)⟩, ⟨(.except (.both (.eq 0 "body") (.both (.eq 1 "2") (.eq 2 "4")))), (some 726843)⟩],
  -- act-1998-150
  [⟨(.both (.eq 0 "body") (.eq 1 "3")), (some 729734)⟩, ⟨(.except (.both (.eq 0 "body") (.eq 1 "3"))), (some 729790)⟩],
  -- act-1994-046
  [⟨(.both (.eq 0 "body") (.eq 1 "8")), (some 728257)⟩, ⟨(.except (.both (.eq 0 "body") (.eq 1 "8"))), (some 728141)⟩],
  -- act-2000-075
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "12")) (.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.eq 3 "14")) (.either (.both (.eq 0 "body") (.eq 3 "15")) (.both (.eq 0 "body") (.eq 3 "18")))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "19") (.eq 4 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "3"))))), (some 732128)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 3 "12")) (.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.eq 3 "14")) (.either (.both (.eq 0 "body") (.eq 3 "15")) (.both (.eq 0 "body") (.eq 3 "18")))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "19") (.eq 4 "1"))) (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 6 "3")))))), (some 731247)⟩],
  -- act-1989-146
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.both (.eq 0 "body") (.eq 1 "3"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "8")) (.either (.both (.eq 0 "body") (.eq 3 "9")) (.both (.eq 0 "body") (.eq 3 "14")))) (.both (.eq 0 "schedule") (.eq 5 "4")))), (some 726468)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.both (.eq 0 "body") (.eq 1 "3"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "8")) (.either (.both (.eq 0 "body") (.eq 3 "9")) (.both (.eq 0 "body") (.eq 3 "14")))) (.both (.eq 0 "schedule") (.eq 5 "4"))))), (some 726649)⟩],
  -- act-2015-024
  [⟨(.both (.eq 0 "schedule") (.both (.eq 5 "8.26") (.eq 8 "10"))), none⟩, ⟨(.except (.both (.eq 0 "schedule") (.both (.eq 5 "8.26") (.eq 8 "10")))), (some 736511)⟩],
  -- act-1998-086
  [⟨(.both (.eq 0 "body") (.eq 11 "3")), (some 729633)⟩, ⟨(.both (.eq 0 "body") (.eq 3 "189")), none⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 11 "3")) (.both (.eq 0 "body") (.eq 3 "189")))), (some 729602)⟩],
  -- act-1993-105
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.either (.both (.eq 0 "body") (.eq 1 "5")) (.both (.eq 0 "body") (.eq 1 "7"))))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 9 "PublicSectorManagementAct1988"))) (.both (.eq 0 "schedule") (.eq 5 "4")))), (some 728052)⟩, ⟨(.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 9 "CoronersAct1980"))), none⟩, ⟨(.except (.either (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "4")) (.either (.both (.eq 0 "body") (.eq 1 "5")) (.both (.eq 0 "body") (.eq 1 "7"))))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 9 "PublicSectorManagementAct1988"))) (.both (.eq 0 "schedule") (.eq 5 "4")))) (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 9 "CoronersAct1980"))))), (some 728110)⟩],
  -- act-1989-147
  [⟨(.either (.both (.eq 0 "body") (.eq 1 "7")) (.either (.either (.both (.eq 0 "body") (.eq 3 "121")) (.either (.both (.eq 0 "body") (.eq 3 "122")) (.either (.both (.eq 0 "body") (.eq 3 "125")) (.either (.both (.eq 0 "body") (.eq 3 "129")) (.either (.both (.eq 0 "body") (.eq 3 "130")) (.either (.both (.eq 0 "body") (.eq 3 "140")) (.both (.eq 0 "body") (.eq 3 "142")))))))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.either (.both (.eq 0 "body") (.both (.eq 3 "141") (.eq 9 "BuildingServicesCorporationActAndRegulation1987"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 9 "BuildingServicesCorporationActAndRegulation1987"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "6"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "7"))))))))))))))), (some 726430)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 1 "7")) (.either (.either (.both (.eq 0 "body") (.eq 3 "121")) (.either (.both (.eq 0 "body") (.eq 3 "122")) (.either (.both (.eq 0 "body") (.eq 3 "125")) (.either (.both (.eq 0 "body") (.eq 3 "129")) (.either (.both (.eq 0 "body") (.eq 3 "130")) (.either (.both (.eq 0 "body") (.eq 3 "140")) (.both (.eq 0 "body") (.eq 3 "142")))))))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.either (.both (.eq 0 "body") (.both (.eq 3 "141") (.eq 9 "BuildingServicesCorporationActAndRegulation1987"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.eq 9 "BuildingServicesCorporationActAndRegulation1987"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "2"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "3"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "6"))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.eq 6 "7")))))))))))))))), (some 726547)⟩],
  -- act-1991-060
  [⟨(.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.either (.both (.eq 0 "body") (.eq 3 "15")) (.both (.eq 0 "body") (.eq 3 "18"))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.both (.eq 8 "4") (.both (.eq 10 "a") (.eq 9 "PublicSectorManagementAct1988"))))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.both (.eq 1 "2") (.eq 6 "3")))))))), (some 727182)⟩, ⟨(.both (.eq 0 "schedule") (.both (.eq 5 "3") (.both (.eq 8 "2") (.eq 9 "EnvironmentalRestorationAndRehabilitationTrustAct1990")))), (some 727380)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.either (.both (.eq 0 "body") (.eq 3 "15")) (.both (.eq 0 "body") (.eq 3 "18"))) (.either (.both (.eq 0 "schedule") (.eq 5 "1")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.both (.eq 8 "4") (.both (.eq 10 "a") (.eq 9 "PublicSectorManagementAct1988"))))) (.both (.eq 0 "schedule") (.both (.eq 5 "4") (.both (.eq 1 "2") (.eq 6 "3")))))))) (.both (.eq 0 "schedule") (.both (.eq 5 "3") (.both (.eq 8 "2") (.eq 9 "EnvironmentalRestorationAndRehabilitationTrustAct1990")))))), (some 727258)⟩],
  -- act-2003-014
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.both (.eq 0 "body") (.eq 3 "28")))) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.both (.eq 0 "schedule") (.eq 5 "3.1")))), (some 732212)⟩, ⟨(.both (.eq 0 "schedule") (.eq 5 "3.3")), (some 732240)⟩, ⟨(.both (.eq 0 "schedule") (.eq 5 "3.2")), none⟩, ⟨(.except (.either (.either (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.both (.eq 0 "body") (.eq 3 "28")))) (.either (.both (.eq 0 "schedule") (.eq 5 "2")) (.both (.eq 0 "schedule") (.eq 5 "3.1")))) (.either (.both (.eq 0 "schedule") (.eq 5 "3.3")) (.both (.eq 0 "schedule") (.eq 5 "3.2"))))), (some 731445)⟩],
  -- act-1995-095
  [⟨(.either (.both (.eq 0 "schedule") (.eq 5 "4.1")) (.either (.both (.eq 0 "schedule") (.eq 5 "4.8")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4.6") (.both (.eq 8 "4") (.eq 9 "ElectricitySafetyAct1945-s6B")))) (.both (.eq 0 "schedule") (.both (.eq 5 "4.14") (.both (.eq 8 "1") (.eq 9 "IPARTAct1992-Sch1-FirstStatePower-MacquarieGeneration"))))))), none⟩, ⟨(.except (.either (.both (.eq 0 "schedule") (.eq 5 "4.1")) (.either (.both (.eq 0 "schedule") (.eq 5 "4.8")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "4.6") (.both (.eq 8 "4") (.eq 9 "ElectricitySafetyAct1945-s6B")))) (.both (.eq 0 "schedule") (.both (.eq 5 "4.14") (.both (.eq 8 "1") (.eq 9 "IPARTAct1992-Sch1-FirstStatePower-MacquarieGeneration")))))))), (some 728719)⟩],
  -- act-1998-111
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.both (.eq 0 "body") (.eq 1 "2"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "91")) (.either (.both (.eq 0 "body") (.eq 3 "92")) (.either (.both (.eq 0 "body") (.eq 3 "93")) (.either (.both (.eq 0 "body") (.eq 3 "104")) (.both (.eq 0 "body") (.eq 3 "106")))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "105") (.eq 4 "1"))) (.both (.eq 0 "body") (.both (.eq 3 "107") (.both (.eq 4 "1") (.eq 9 "TowTruckAct1989-ss56-60-Part6-Schedules1-2"))))))), (some 729804)⟩, ⟨(.both (.eq 0 "body") (.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.both (.eq 0 "body") (.eq 1 "2"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "91")) (.either (.both (.eq 0 "body") (.eq 3 "92")) (.either (.both (.eq 0 "body") (.eq 3 "93")) (.either (.both (.eq 0 "body") (.eq 3 "104")) (.both (.eq 0 "body") (.eq 3 "106")))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "105") (.eq 4 "1"))) (.both (.eq 0 "body") (.both (.eq 3 "107") (.both (.eq 4 "1") (.eq 9 "TowTruckAct1989-ss56-60-Part6-Schedules1-2"))))))))), (some 730035)⟩, ⟨(.both (.eq 0 "schedule") (.eq 5 "3.1")), none⟩],
  -- act-2015-019
  [⟨(.except (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.both (.eq 8 "2") (.eq 9 "WorkersCompensationMarketPracticeAndPremiumsGuidelines-definition")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "8"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "9"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "22"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "23"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "24"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "26"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "27"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "28"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "29"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "30"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "31"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "37"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "42"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "28"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "32"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "38"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "39"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "15.9") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "15.9") (.eq 8 "3"))) (.both (.eq 0 "schedule") (.both (.eq 5 "15.9") (.eq 8 "4"))))))))))))))))))))))))))), (some 735842)⟩, ⟨(.both (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.both (.eq 8 "2") (.eq 9 "WorkersCompensationMarketPracticeAndPremiumsGuidelines-definition")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "4"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "5"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "8"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "9"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "22"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "23"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "24"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "26"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "27"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "28"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "29"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "30"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "31"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "37"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.eq 8 "42"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "28"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "32"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "38"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 8 "39"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "15.9") (.eq 8 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "15.9") (.eq 8 "3"))) (.both (.eq 0 "schedule") (.both (.eq 5 "15.9") (.eq 8 "4")))))))))))))))))))))))))) (.except (.both (.eq 0 "schedule") (.both (.eq 5 "5") (.both (.eq 8 "28") (.eq 9 "WorkersCompensationAct1987-s172A(8)-RequiredDeposit-definition")))))), (some 736090)⟩],
  -- act-1996-017
  [⟨(.both (.eq 0 "body") (.both (.eq 3 "322") (.eq 4 "3"))), (some 729069)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.both (.eq 3 "322") (.eq 4 "3"))) (.both (.eq 0 "schedule") (.eq 5 "5.4")))), (some 728904)⟩],
  -- act-1998-157
  [⟨(.both (.eq 0 "body") (.eq 3 "28")), (some 738946)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "58")) (.either (.both (.eq 0 "body") (.eq 3 "139")) (.either (.both (.eq 0 "body") (.eq 3 "162")) (.either (.both (.eq 0 "body") (.eq 3 "179")) (.either (.both (.eq 0 "body") (.eq 3 "180")) (.either (.both (.eq 0 "body") (.eq 3 "185")) (.either (.both (.eq 0 "body") (.eq 3 "186")) (.either (.both (.eq 0 "body") (.eq 3 "187")) (.either (.both (.eq 0 "body") (.eq 3 "188")) (.either (.both (.eq 0 "body") (.eq 3 "189")) (.either (.both (.eq 0 "body") (.eq 3 "190")) (.both (.eq 0 "body") (.eq 3 "255"))))))))))))), (some 730668)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "134")) (.either (.both (.eq 0 "body") (.eq 3 "136")) (.either (.both (.eq 0 "body") (.eq 3 "137")) (.either (.both (.eq 0 "body") (.eq 3 "138")) (.either (.both (.eq 0 "body") (.eq 3 "140")) (.either (.both (.eq 0 "body") (.eq 3 "141")) (.either (.both (.eq 0 "body") (.eq 3 "171")) (.both (.eq 0 "body") (.eq 3 "245"))))))))), (some 731411)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "142")) (.either (.both (.eq 0 "body") (.eq 3 "143")) (.either (.both (.eq 0 "body") (.eq 3 "144")) (.either (.both (.eq 0 "body") (.eq 3 "145")) (.either (.both (.eq 0 "body") (.eq 3 "146")) (.either (.both (.eq 0 "body") (.eq 3 "147")) (.either (.both (.eq 0 "body") (.eq 3 "157")) (.both (.eq 0 "body") (.eq 3 "163"))))))))), (some 731561)⟩, ⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "149")) (.either (.both (.eq 0 "body") (.eq 3 "158")) (.either (.both (.eq 0 "body") (.eq 3 "160")) (.either (.both (.eq 0 "body") (.eq 3 "161")) (.either (.both (.eq 0 "body") (.eq 3 "165")) (.either (.both (.eq 0 "body") (.eq 3 "166")) (.either (.both (.eq 0 "body") (.eq 3 "167")) (.either (.both (.eq 0 "body") (.eq 3 "168")) (.both (.eq 0 "body") (.eq 3 "169")))))))))) (.either (.both (.eq 0 "body") (.both (.eq 3 "150") (.eq 4 "1"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "150") (.eq 4 "2"))) (.either (.both (.eq 0 "body") (.both (.eq 3 "150") (.eq 4 "3"))) (.both (.eq 0 "body") (.both (.eq 3 "150") (.eq 4 "4"))))))), (some 731671)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "159")) (.both (.eq 0 "body") (.eq 3 "172"))), (some 733953)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "164")) (.both (.eq 0 "body") (.eq 3 "170"))), (some 732677)⟩, ⟨(.either (.both (.eq 0 "body") (.eq 3 "148")) (.either (.both (.eq 0 "body") (.both (.eq 3 "150") (.eq 4 "5"))) (.both (.eq 0 "body") (.both (.eq 3 "181") (.eq 4 "2"))))), none⟩],
  -- act-1994-045
  [⟨(.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "2")) (.either (.both (.eq 0 "body") (.eq 1 "3")) (.either (.both (.eq 0 "body") (.eq 1 "10")) (.both (.eq 0 "body") (.eq 1 "11")))))) (.both (.both (.eq 0 "schedule") (.eq 5 "1")) (.except (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 9 "LandAndEnvironmentCourtAct1979"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "7")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "8")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "9")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "10")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "11")))) (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "PetroleumOnshoreAct1991") (.eq 8 "5"))))))))))))), (some 728260)⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.eq 1 "2")) (.either (.both (.eq 0 "body") (.eq 1 "3")) (.either (.both (.eq 0 "body") (.eq 1 "10")) (.both (.eq 0 "body") (.eq 1 "11")))))) (.both (.both (.eq 0 "schedule") (.eq 5 "1")) (.except (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.eq 9 "LandAndEnvironmentCourtAct1979"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "7")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "8")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "9")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "10")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "MiningAct1992") (.eq 8 "11")))) (.both (.eq 0 "schedule") (.both (.eq 5 "1") (.both (.eq 9 "PetroleumOnshoreAct1991") (.eq 8 "5")))))))))))))), none⟩],
  -- act-1995-094
  [⟨(.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.both (.eq 1 "7") (.eq 2 "2"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "106")) (.either (.both (.eq 0 "body") (.eq 3 "107")) (.either (.both (.eq 0 "body") (.eq 3 "108")) (.either (.both (.eq 0 "body") (.eq 3 "109")) (.both (.eq 0 "body") (.eq 3 "110")))))) (.either (.both (.eq 0 "schedule") (.eq 5 "3")) (.either (.both (.eq 0 "schedule") (.eq 5 "4")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.eq 8 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "14") (.eq 9 "ElectricitySafetyAct1945-Schedules8-10")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.eq 8 "15"))) (.either (.both (.eq 0 "schedule") (.eq 5 "5.9")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 1 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.both (.eq 1 "2") (.eq 2 "2")))) (.both (.eq 0 "body") (.eq 3 "Dictionary"))))))))))))), (some 728719)⟩, ⟨(.either (.either (.both (.eq 0 "body") (.eq 3 "15")) (.either (.both (.eq 0 "body") (.eq 3 "18")) (.either (.both (.eq 0 "body") (.eq 3 "34")) (.both (.eq 0 "body") (.eq 3 "38"))))) (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "5") (.eq 9 "ElectricitySafetyAct1945-ss6FB-7I-Part3C-ss26B-26I-26Q"))))), (some 728954)⟩, ⟨(.both (.eq 0 "body") (.eq 3 "31")), (some 729570)⟩, ⟨(.both (.eq 0 "body") (.eq 3 "88")), (some 729206)⟩, ⟨(.both (.eq 0 "schedule") (.both (.eq 5 "5.2") (.eq 8 "7"))), (some 730302)⟩, ⟨(.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "5") (.eq 9 "ElectricitySafetyAct1945-s15")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "16") (.eq 9 "ElectricitySafetyAct1945-Schedule11-clause24")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.both (.eq 6 "16") (.eq 7 "3")))) (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.both (.eq 6 "16") (.eq 7 "4"))))))), none⟩, ⟨(.except (.either (.either (.both (.eq 0 "body") (.eq 1 "1")) (.either (.both (.eq 0 "body") (.both (.eq 1 "7") (.eq 2 "2"))) (.either (.either (.both (.eq 0 "body") (.eq 3 "106")) (.either (.both (.eq 0 "body") (.eq 3 "107")) (.either (.both (.eq 0 "body") (.eq 3 "108")) (.either (.both (.eq 0 "body") (.eq 3 "109")) (.both (.eq 0 "body") (.eq 3 "110")))))) (.either (.both (.eq 0 "schedule") (.eq 5 "3")) (.either (.both (.eq 0 "schedule") (.eq 5 "4")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.eq 8 "6"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "14") (.eq 9 "ElectricitySafetyAct1945-Schedules8-10")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.eq 8 "15"))) (.either (.both (.eq 0 "schedule") (.eq 5 "5.9")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.eq 1 "1"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.both (.eq 1 "2") (.eq 2 "2")))) (.both (.eq 0 "body") (.eq 3 "Dictionary"))))))))))))) (.either (.either (.either (.both (.eq 0 "body") (.eq 3 "15")) (.either (.both (.eq 0 "body") (.eq 3 "18")) (.either (.both (.eq 0 "body") (.eq 3 "34")) (.both (.eq 0 "body") (.eq 3 "38"))))) (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "5") (.eq 9 "ElectricitySafetyAct1945-ss6FB-7I-Part3C-ss26B-26I-26Q"))))) (.either (.both (.eq 0 "body") (.eq 3 "31")) (.either (.both (.eq 0 "body") (.eq 3 "88")) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.2") (.eq 8 "7"))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "5") (.eq 9 "ElectricitySafetyAct1945-s15")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "5.1") (.both (.eq 8 "16") (.eq 9 "ElectricitySafetyAct1945-Schedule11-clause24")))) (.either (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.both (.eq 6 "16") (.eq 7 "3")))) (.both (.eq 0 "schedule") (.both (.eq 5 "6") (.both (.eq 6 "16") (.eq 7 "4"))))))))))))), (some 728789)⟩],
  -- C2024C00627
  [⟨(.either (.both (.eq 0 "body") (.eq 3 "1")) (.either (.both (.eq 0 "body") (.eq 3 "2")) (.either (.both (.eq 0 "body") (.eq 3 "3")) (.either (.both (.eq 0 "body") (.eq 3 "4")) (.either (.both (.eq 0 "body") (.eq 3 "5")) (.either (.both (.eq 0 "body") (.eq 3 "6")) (.either (.both (.eq 0 "body") (.eq 3 "7")) (.either (.both (.eq 0 "body") (.eq 3 "8")) (.either (.both (.eq 0 "body") (.eq 3 "9")) (.either (.both (.eq 0 "body") (.eq 3 "10")) (.either (.both (.eq 0 "body") (.eq 3 "11")) (.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.eq 3 "14")) (.either (.both (.eq 0 "body") (.eq 3 "15")) (.either (.both (.eq 0 "body") (.eq 3 "16")) (.either (.both (.eq 0 "body") (.eq 3 "17")) (.either (.both (.eq 0 "body") (.eq 3 "18")) (.either (.both (.eq 0 "body") (.eq 3 "21")) (.either (.both (.eq 0 "body") (.eq 3 "22")) (.either (.both (.eq 0 "body") (.eq 3 "23")) (.either (.both (.eq 0 "body") (.eq 3 "24")) (.either (.both (.eq 0 "body") (.eq 3 "25")) (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.either (.both (.eq 0 "body") (.eq 3 "28")) (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "32")) (.either (.both (.eq 0 "body") (.eq 3 "33")) (.either (.both (.eq 0 "body") (.eq 3 "34")) (.either (.both (.eq 0 "body") (.eq 3 "35")) (.either (.both (.eq 0 "body") (.eq 3 "36")) (.either (.both (.eq 0 "body") (.eq 3 "68")) (.either (.both (.eq 0 "body") (.eq 3 "69")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.either (.both (.eq 0 "body") (.eq 3 "71")) (.either (.both (.eq 0 "body") (.eq 3 "72")) (.both (.eq 0 "body") (.eq 3 "73")))))))))))))))))))))))))))))))))))))), (some 730567)⟩, ⟨(.except (.either (.both (.eq 0 "body") (.eq 3 "1")) (.either (.both (.eq 0 "body") (.eq 3 "2")) (.either (.both (.eq 0 "body") (.eq 3 "3")) (.either (.both (.eq 0 "body") (.eq 3 "4")) (.either (.both (.eq 0 "body") (.eq 3 "5")) (.either (.both (.eq 0 "body") (.eq 3 "6")) (.either (.both (.eq 0 "body") (.eq 3 "7")) (.either (.both (.eq 0 "body") (.eq 3 "8")) (.either (.both (.eq 0 "body") (.eq 3 "9")) (.either (.both (.eq 0 "body") (.eq 3 "10")) (.either (.both (.eq 0 "body") (.eq 3 "11")) (.either (.both (.eq 0 "body") (.eq 3 "13")) (.either (.both (.eq 0 "body") (.eq 3 "14")) (.either (.both (.eq 0 "body") (.eq 3 "15")) (.either (.both (.eq 0 "body") (.eq 3 "16")) (.either (.both (.eq 0 "body") (.eq 3 "17")) (.either (.both (.eq 0 "body") (.eq 3 "18")) (.either (.both (.eq 0 "body") (.eq 3 "21")) (.either (.both (.eq 0 "body") (.eq 3 "22")) (.either (.both (.eq 0 "body") (.eq 3 "23")) (.either (.both (.eq 0 "body") (.eq 3 "24")) (.either (.both (.eq 0 "body") (.eq 3 "25")) (.either (.both (.eq 0 "body") (.eq 3 "26")) (.either (.both (.eq 0 "body") (.eq 3 "27")) (.either (.both (.eq 0 "body") (.eq 3 "28")) (.either (.both (.eq 0 "body") (.eq 3 "29")) (.either (.both (.eq 0 "body") (.eq 3 "32")) (.either (.both (.eq 0 "body") (.eq 3 "33")) (.either (.both (.eq 0 "body") (.eq 3 "34")) (.either (.both (.eq 0 "body") (.eq 3 "35")) (.either (.both (.eq 0 "body") (.eq 3 "36")) (.either (.both (.eq 0 "body") (.eq 3 "68")) (.either (.both (.eq 0 "body") (.eq 3 "69")) (.either (.both (.eq 0 "body") (.eq 3 "70")) (.either (.both (.eq 0 "body") (.eq 3 "71")) (.either (.both (.eq 0 "body") (.eq 3 "72")) (.both (.eq 0 "body") (.eq 3 "73"))))))))))))))))))))))))))))))))))))))), (some 730851)⟩],
]
end LexAustralis.Provisions
