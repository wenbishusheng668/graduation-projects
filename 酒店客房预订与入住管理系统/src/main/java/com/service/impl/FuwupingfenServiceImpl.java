package com.service.impl;

import org.springframework.stereotype.Service;
import java.util.Map;
import java.util.List;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.mapper.EntityWrapper;
import com.baomidou.mybatisplus.plugins.Page;
import com.baomidou.mybatisplus.service.impl.ServiceImpl;
import com.utils.PageUtils;
import com.utils.Query;


import com.dao.FuwupingfenDao;
import com.entity.FuwupingfenEntity;
import com.service.FuwupingfenService;
import com.entity.vo.FuwupingfenVO;
import com.entity.view.FuwupingfenView;

@Service("fuwupingfenService")
public class FuwupingfenServiceImpl extends ServiceImpl<FuwupingfenDao, FuwupingfenEntity> implements FuwupingfenService {
	
	
    @Override
    public PageUtils queryPage(Map<String, Object> params) {
        Page<FuwupingfenEntity> page = this.selectPage(
                new Query<FuwupingfenEntity>(params).getPage(),
                new EntityWrapper<FuwupingfenEntity>()
        );
        return new PageUtils(page);
    }
    
    @Override
	public PageUtils queryPage(Map<String, Object> params, Wrapper<FuwupingfenEntity> wrapper) {
		  Page<FuwupingfenView> page =new Query<FuwupingfenView>(params).getPage();
	        page.setRecords(baseMapper.selectListView(page,wrapper));
	    	PageUtils pageUtil = new PageUtils(page);
	    	return pageUtil;
 	}

    
    @Override
	public List<FuwupingfenVO> selectListVO(Wrapper<FuwupingfenEntity> wrapper) {
 		return baseMapper.selectListVO(wrapper);
	}
	
	@Override
	public FuwupingfenVO selectVO(Wrapper<FuwupingfenEntity> wrapper) {
 		return baseMapper.selectVO(wrapper);
	}
	
	@Override
	public List<FuwupingfenView> selectListView(Wrapper<FuwupingfenEntity> wrapper) {
		return baseMapper.selectListView(wrapper);
	}

	@Override
	public FuwupingfenView selectView(Wrapper<FuwupingfenEntity> wrapper) {
		return baseMapper.selectView(wrapper);
	}

    @Override
    public List<Map<String, Object>> selectValue(Map<String, Object> params, Wrapper<FuwupingfenEntity> wrapper) {
        return baseMapper.selectValue(params, wrapper);
    }

    @Override
    public List<Map<String, Object>> selectTimeStatValue(Map<String, Object> params, Wrapper<FuwupingfenEntity> wrapper) {
        return baseMapper.selectTimeStatValue(params, wrapper);
    }

    @Override
    public List<Map<String, Object>> selectGroup(Map<String, Object> params, Wrapper<FuwupingfenEntity> wrapper) {
        return baseMapper.selectGroup(params, wrapper);
    }




}
